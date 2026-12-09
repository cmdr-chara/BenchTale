#!/usr/bin/env python3
"""QLoRA SFT training script for Qwen3-VL-4B-Instruct (or 8B) on a 16 GB NVIDIA T4.

Trains a single general Undertale model on the merged JSONL splits produced by:
  - `scripts/build_utdr_sft.py` (BenchTale playlog, notes, hints, ATIF, scripts, TAS)
  - optional private `utdr-dataset-toolkit` (`v6_ch5`) train/validation JSONL files

Supports both text-only chat examples and multimodal examples (when `images` paths
exist on disk) in the same batch. Designed for Google Colab / single T4 16 GB VRAM
(4-bit NF4 + fp16 compute + gradient checkpointing + 8-bit AdamW).

Install dependencies (Colab / T4):
  pip install -U torch transformers>=4.51 accelerate peft bitsandbytes trl qwen-vl-utils pillow

Usage:
  # 1) Build BenchTale SFT JSONL (optionally with TAS transitions)
  python scripts/build_utdr_sft.py --out out/utdr_sft --include-tas --tas-max-samples 3000 --tas-frames-dir tas_data/dataset/frames

  # 2) Train Qwen3-VL-4B-Instruct on T4 16 GB (optionally merging private UTDR train.jsonl)
  python scripts/train_qwen3vl_t4.py \
    --train-jsonl out/utdr_sft/train.jsonl \
    --extra-train-jsonl /path/to/utdr_v6/train.jsonl \
    --val-jsonl out/utdr_sft/validation.jsonl \
    --output-dir out/qwen3vl_4b_undertale_lora
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


def load_merged_jsonl(paths: list[Path]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for p in paths:
        if not p or not p.is_file():
            continue
        with p.open(encoding="utf-8-sig") as f:
            for line in f:
                if not line.strip():
                    continue
                obj = json.loads(line)
                dig = hashlib.sha256(
                    " ".join(json.dumps(obj["messages"], ensure_ascii=False, sort_keys=True).lower().split()).encode()
                ).hexdigest()
                if dig in seen:
                    continue
                seen.add(dig)
                rows.append(obj)
    return rows


def to_qwen_vl_conversation(row: dict[str, Any]) -> tuple[list[dict[str, Any]], list[Path]]:
    """Convert UTDR chat-example row into Qwen3-VL multimodal message list."""
    img_paths = [Path(p) for p in (row.get("images") or []) if Path(p).is_file()]
    convo: list[dict[str, Any]] = []
    for msg in row["messages"]:
        role = msg["role"]
        text = msg["content"]
        if role == "user" and img_paths:
            content: list[dict[str, Any]] = [{"type": "image", "image": str(p)} for p in img_paths]
            content.append({"type": "text", "text": text})
            convo.append({"role": role, "content": content})
        else:
            convo.append({"role": role, "content": [{"type": "text", "text": text}]})
    return convo, img_paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Fine-tune Qwen3-VL-4B/8B with QLoRA on a 16 GB T4.")
    parser.add_argument("--model", type=str, default="Qwen/Qwen3-VL-4B-Instruct")
    parser.add_argument("--train-jsonl", type=Path, required=True)
    parser.add_argument("--extra-train-jsonl", type=Path, action="append", default=[], help="Additional UTDR JSONL files to merge")
    parser.add_argument("--val-jsonl", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=Path("out/qwen3vl_4b_undertale_lora"))
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--grad-accum", type=int, default=16)
    parser.add_argument("--lr", type=float, default=1.5e-4)
    parser.add_argument("--max-seq-len", type=int, default=2048)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--train-vision", action="store_true", help="Also apply LoRA to vision projection/merger layers")
    parser.add_argument("--dry-run", action="store_true", help="Validate dataset loading and exit without GPU")
    args = parser.parse_args()

    train_paths = [args.train_jsonl, *args.extra_train_jsonl]
    train_rows = load_merged_jsonl(train_paths)
    val_rows = load_merged_jsonl([args.val_jsonl]) if args.val_jsonl else []

    mm_count = sum(1 for r in train_rows if any(Path(p).is_file() for p in (r.get("images") or [])))
    print(f"Loaded {len(train_rows)} train records ({mm_count} multimodal), {len(val_rows)} val records.")
    if not train_rows:
        raise SystemExit("No training records found.")
    if args.dry_run:
        sample_convo, sample_imgs = to_qwen_vl_conversation(train_rows[0])
        print("DRY_RUN_OK", {"sample_roles": [m["role"] for m in sample_convo], "sample_images": len(sample_imgs)})
        return 0

    import torch
    from PIL import Image
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from torch.utils.data import Dataset
    from transformers import (
        AutoModelForImageTextToText,
        AutoProcessor,
        BitsAndBytesConfig,
        Trainer,
        TrainingArguments,
    )

    # T4 (sm_75) uses fp16, not bf16
    use_bf16 = torch.cuda.is_available() and torch.cuda.get_device_capability(0)[0] >= 8
    compute_dtype = torch.bfloat16 if use_bf16 else torch.float16

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=compute_dtype,
    )

    processor = AutoProcessor.from_pretrained(args.model, min_pixels=160 * 120, max_pixels=320 * 240)
    model = AutoModelForImageTextToText.from_pretrained(
        args.model,
        quantization_config=bnb_config,
        device_map="auto",
        torch_dtype=compute_dtype,
    )
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)

    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
    if args.train_vision:
        target_modules.extend(["qkv", "proj", "linear_fc1", "linear_fc2"])

    lora_cfg = LoraConfig(
        r=args.lora_r,
        lora_alpha=args.lora_alpha,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=target_modules,
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    class UndertaleVLDataset(Dataset):
        def __init__(self, rows: list[dict[str, Any]]):
            self.rows = rows

        def __len__(self) -> int:
            return len(self.rows)

        def __getitem__(self, idx: int) -> dict[str, Any]:
            return self.rows[idx]

    def collate_fn(batch: list[dict[str, Any]]) -> dict[str, Any]:
        texts: list[str] = []
        all_images: list[Any] = []
        has_any_image = False

        for row in batch:
            convo, img_paths = to_qwen_vl_conversation(row)
            text = processor.apply_chat_template(convo, tokenize=False, add_generation_prompt=False)
            texts.append(text)
            if img_paths:
                has_any_image = True
                all_images.extend(Image.open(p).convert("RGB") for p in img_paths)

        kwargs: dict[str, Any] = {
            "text": texts,
            "padding": True,
            "truncation": True,
            "max_length": args.max_seq_len,
            "return_tensors": "pt",
        }
        if has_any_image:
            kwargs["images"] = all_images

        enc = processor(**kwargs)
        labels = enc["input_ids"].clone()
        pad_id = processor.tokenizer.pad_token_id
        if pad_id is not None:
            labels[labels == pad_id] = -100
        enc["labels"] = labels
        return enc

    training_args = TrainingArguments(
        output_dir=str(args.output_dir),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        warmup_ratio=0.05,
        lr_scheduler_type="cosine",
        optim="paged_adamw_8bit",
        fp16=not use_bf16,
        bf16=use_bf16,
        gradient_checkpointing=True,
        logging_steps=10,
        save_strategy="epoch",
        eval_strategy="epoch" if val_rows else "no",
        remove_unused_columns=False,
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=UndertaleVLDataset(train_rows),
        eval_dataset=UndertaleVLDataset(val_rows) if val_rows else None,
        data_collator=collate_fn,
    )
    trainer.train()
    model.save_pretrained(args.output_dir)
    processor.save_pretrained(args.output_dir)
    print(f"Saved QLoRA adapter to {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
