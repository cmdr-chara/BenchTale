#!/usr/bin/env python3
"""Build UTDR-toolkit-compatible SFT JSONL splits from BenchTale datasets.

Outputs train.jsonl / validation.jsonl / test.jsonl following the exact
cmdr-chara/utdr-dataset-toolkit chat-example schema:
  {"id": str, "synthetic": false, "task": str, "messages": [system, user, assistant]}
plus optional multimodal TAS action records (with frame paths) for Qwen3-VL.

Also enforces the same normalized-digest cross-split deduplication used by
utdr-dataset-toolkit/scripts/validate_public_release.py.

Usage:
  python scripts/build_utdr_sft.py --out out/utdr_sft
  python scripts/build_utdr_sft.py --out out/utdr_sft --include-tas --tas-frames-dir tas_data/dataset/frames
"""

from __future__ import annotations

import argparse
import csv
import glob
import gzip
import hashlib
import json
import os
import re
from pathlib import Path

SYSTEM_AGENT = (
    "You are an autonomous Undertale True Pacifist agent (LV1, 0 kills). "
    "Reason accurately from game state, mechanics, and past observations, "
    "and output clear explanations, concrete actions, or clean Python control code."
)
SYSTEM_NARRATION = (
    "You are playing Undertale True Pacifist (LV1, 0 kills). "
    "Explain your decision and emotional rationale in first person grounded in the current room and plot state."
)
SYSTEM_HINT = (
    "You are diagnosing a stall in an autonomous Undertale True Pacifist playthrough. "
    "Identify the exact execution or geometry bottleneck and give the minimal corrective action."
)
SYSTEM_TAS = (
    "You are a frame-accurate Undertale True Pacifist policy. "
    "Given the current game frame(s) and recent action history, output the exact multi-hot key state "
    "from {L, U, R, D, z, x, c, enter, shift, ctrl} or NONE."
)

KEY_COLS = ("L", "U", "R", "D", "z", "x", "c", "enter", "shift", "ctrl")


def normalized_digest(messages: list[dict]) -> str:
    encoded = json.dumps(messages, ensure_ascii=False, sort_keys=True)
    normalized = " ".join(encoded.lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def assign_split(key: str, val_ratio: float, test_ratio: float) -> str:
    h = int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:8], 16) / 0xFFFFFFFF
    if h < test_ratio:
        return "test"
    if h < test_ratio + val_ratio:
        return "validation"
    return "train"


def make_record(rec_id: str, task: str, system: str, user: str, assistant: str, extra: dict | None = None) -> dict:
    row = {
        "id": rec_id,
        "synthetic": False,
        "task": task,
        "messages": [
            {"role": "system", "content": system.strip()},
            {"role": "user", "content": user.strip()},
            {"role": "assistant", "content": assistant.strip()},
        ],
    }
    if extra:
        row.update(extra)
    return row


def extract_playlog_examples(repo_root: Path) -> list[dict]:
    """Build narration-augmented examples aligned via dataset_swe1/timeline.csv."""
    playlog_lines = (repo_root / "dataset_swe1" / "playlog.md").read_text(encoding="utf-8", errors="replace").splitlines()
    timeline_path = repo_root / "dataset_swe1" / "timeline.csv"
    records: list[dict] = []

    with timeline_path.open(encoding="utf-8") as f:
        for idx, row in enumerate(csv.DictReader(f), 1):
            s, e = int(row["line_start"]), int(row["line_end"])
            excerpt = "\n".join(playlog_lines[s - 1 : e]).strip()
            if not excerpt:
                continue
            # Chunk long epilogue sections to keep examples focused (~2,500 chars)
            chunks = [excerpt[i : i + 2500] for i in range(0, len(excerpt), 2500)]
            for c_idx, chunk in enumerate(chunks):
                user_prompt = (
                    f"Region: {row['region']} | Room: {row['room']} | Plot: {row['plot']}\n"
                    f"Situation: {row['section']} ({row['notes']}).\n"
                    f"Narrate what happened and why you made your decisions."
                )
                rec_id = f"benchtale_playlog_{idx:03d}_{c_idx:02d}"
                records.append(make_record(rec_id, "playlog_narration", SYSTEM_NARRATION, user_prompt, chunk))
    return records


def extract_notes_examples(repo_root: Path) -> list[dict]:
    """Build operational mechanics Q&A from dataset_swe1/notes.md sections."""
    text = (repo_root / "dataset_swe1" / "notes.md").read_text(encoding="utf-8", errors="replace")
    sections = re.split(r"(?m)^##\s+", text)
    records: list[dict] = []
    for idx, sec in enumerate(sections[1:], 1):
        lines = sec.strip().splitlines()
        if len(lines) < 2:
            continue
        title = lines[0].strip()
        body = "\n".join(lines[1:]).strip()
        if len(body) < 80:
            continue
        body = body[:3500]
        user_prompt = f"Summarize the verified Undertale mechanics, geometry, and operational strategy for: {title}"
        records.append(make_record(f"benchtale_notes_{idx:03d}", "gameplay_mechanics", SYSTEM_AGENT, user_prompt, body))
    return records


def extract_hint_examples(repo_root: Path) -> list[dict]:
    """Build failure-mode diagnosis examples from dataset_swe1/hints/ANALYSIS.md + raw hints."""
    hints_dir = repo_root / "dataset_swe1" / "hints"
    analysis = (hints_dir / "ANALYSIS.md").read_text(encoding="utf-8", errors="replace")
    records: list[dict] = []
    # Parse table rows from ANALYSIS.md
    row_re = re.compile(r"^\|\s*(\d+)\s*\|\s*`(resume_[^`]+)`\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|")
    for line in analysis.splitlines():
        m = row_re.match(line.strip())
        if not m:
            continue
        num, fname, cat, wall, info, pl_ref, ttb = [x.strip() for x in m.groups()]
        if "Misdirect" in cat:
            continue
        user_prompt = (
            f"Stall category: {cat}\n"
            f"Observed wall: {wall}\n"
            f"What is the root cause and minimal fix to break this stall?"
        )
        assistant = f"{info} (Breakthrough reference: playlog {pl_ref}, time to breakthrough: {ttb})."
        records.append(make_record(f"benchtale_hint_{int(num):02d}", "failure_mode_diagnosis", SYSTEM_HINT, user_prompt, assistant))
    return records


def extract_atif_examples(repo_root: Path, max_per_export: int = 80) -> list[dict]:
    """Extract (reasoning + tool_call) turns from ATIF-v1.7 exports."""
    records: list[dict] = []
    for path in sorted(glob.glob(str(repo_root / "dataset_swe1" / "exports" / "*"))):
        if path.endswith("FORMAT.md"):
            continue
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        sess = data.get("session_id", Path(path).stem)
        steps = data.get("steps", [])
        last_obs = "Session started."
        taken = 0
        for s in steps:
            if s.get("source") == "user" and s.get("message"):
                last_obs = s["message"][:2000]
                continue
            if s.get("source") != "agent":
                continue
            reasoning = (s.get("reasoning_content") or "").strip()
            tcs = s.get("tool_calls") or []
            if not reasoning or not tcs:
                continue
            if taken < max_per_export:
                tc_summary = json.dumps(
                    [{"tool": tc.get("function_name"), "arguments": tc.get("arguments")} for tc in tcs],
                    ensure_ascii=False,
                )[:2000]
                user_prompt = f"Session {sess}, step {s.get('step_id')}.\nLast observation:\n{last_obs[:2000]}\nDecide the next action."
                assistant = f"<think>\n{reasoning[:2000]}\n</think>\n{tc_summary}"
                records.append(
                    make_record(f"benchtale_atif_{sess}_{s.get('step_id'):03d}", "agentic_tool_trace", SYSTEM_AGENT, user_prompt, assistant)
                )
                taken += 1
            # Update observation for next step
            obs_res = (s.get("observation") or {}).get("results") or []
            if obs_res:
                last_obs = "\n".join(str(r.get("content", "")) for r in obs_res)[:2000]
    return records


def extract_script_examples(repo_root: Path) -> list[dict]:
    """Extract final/working controller scripts listed in scripts/INDEX.md."""
    index_text = (repo_root / "dataset_swe1" / "scripts" / "INDEX.md").read_text(encoding="utf-8", errors="replace")
    scripts_dir = repo_root / "dataset_swe1" / "scripts"
    records: list[dict] = []
    row_re = re.compile(r"^\|\s*`([^`]+\.py)`\s*\|\s*\*\*FINAL\*\*\s*\|\s*(\d+)\s*\|\s*([^|]+)\|")
    for line in index_text.splitlines():
        m = row_re.match(line.strip())
        if not m:
            continue
        fname, _lines, desc = [x.strip() for x in m.groups()]
        src_path = scripts_dir / fname
        if not src_path.is_file():
            continue
        code = src_path.read_text(encoding="utf-8", errors="replace").strip()
        if len(code) > 8000:
            code = code[:8000] + "\n# ... (truncated)"
        user_prompt = f"Write a Python controller script (`{fname}`) for the BenchTale harness: {desc}"
        assistant = f"```python\n{code}\n```"
        records.append(make_record(f"benchtale_script_{fname[:-3]}", "motor_control_code", SYSTEM_AGENT, user_prompt, assistant))
    return records


def extract_tas_examples(repo_root: Path, frames_dir: str | None, max_samples: int, window: int = 4) -> list[dict]:
    """Subsample tas_data/dataset/labels.csv on action-change frames for VLM SFT."""
    labels_path = repo_root / "tas_data" / "dataset" / "labels.csv"
    rows: list[tuple[int, int, str]] = []
    with labels_path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pressed = "+".join(k for k in KEY_COLS if r[k] == "1") or "NONE"
            rows.append((int(r["frame"]), int(r["video_idx"]), pressed))

    # Keep frames where action changes (high-information transitions)
    candidates = [i for i in range(window, len(rows)) if rows[i][2] != rows[i - 1][2]]
    stride = max(1, len(candidates) // max_samples) if max_samples > 0 else 1
    selected = candidates[::stride][:max_samples]

    records: list[dict] = []
    for idx in selected:
        fr, vidx, act = rows[idx]
        hist = [rows[idx - k][2] for k in range(window, 0, -1)]
        frame_refs = [rows[idx - k][1] for k in range(window - 1, -1, -1)]
        user_prompt = (
            f"Game frame {fr} (video_idx={vidx}, t={fr/30.0:.2f}s).\n"
            f"Previous {window} actions: {' -> '.join(hist)}.\n"
            f"Predict the next multi-hot key press."
        )
        extra = None
        if frames_dir:
            extra = {"images": [f"{frames_dir.rstrip('/')}/{v:06d}.jpg" for v in frame_refs]}
        records.append(make_record(f"benchtale_tas_{fr:06d}", "tas_action_prediction", SYSTEM_TAS, user_prompt, act, extra=extra))
    return records


SYSTEM_WIKI = (
    "You are an expert Undertale encyclopedia assistant covering all routes, major and minor endings, "
    "enemies, items, mechanics, secrets, and console exclusives (PC, PlayStation, Nintendo Switch, Xbox). "
    "Answer accurately and concisely."
)


def extract_wiki_examples(repo_root: Path, max_chunk_chars: int = 3500) -> list[dict]:
    """Convert wiki_data/undertale_wiki.jsonl.gz (CC BY-SA 4.0) into wiki_knowledge SFT examples."""
    wiki_path = repo_root / "wiki_data" / "undertale_wiki.jsonl.gz"
    if not wiki_path.is_file():
        return []
    records: list[dict] = []
    with gzip.open(wiki_path, "rt", encoding="utf-8") as gz:
        for line in gz:
            if not line.strip():
                continue
            art = json.loads(line)
            title = art["title"]
            url = art.get("url", "")
            text = art.get("text", "").strip()
            if len(text) < 80:
                continue
            # Split by level-2 sections (## ...) so large pages (Endings, Neutral Route, bosses) stay focused
            parts = re.split(r"(?m)^(?=## )", text)
            for idx, part in enumerate(parts):
                part = part.strip()
                if len(part) < 80:
                    continue
                if part.startswith("## "):
                    first_nl = part.find("\n")
                    sec_title = part[3:first_nl].strip() if first_nl != -1 else part[3:].strip()
                    body = part[first_nl + 1 :].strip() if first_nl != -1 else ""
                else:
                    sec_title = "Overview"
                    body = part
                if len(body) < 60:
                    continue
                if len(body) > max_chunk_chars:
                    body = body[:max_chunk_chars].rstrip() + "\n..."
                user_prompt = (
                    f"Explain Undertale wiki topic '{title}' — section: {sec_title}."
                    if sec_title != "Overview"
                    else f"Explain Undertale wiki topic '{title}' (mechanics, role, route/version details)."
                )
                assistant = f"{body}\n\n(Source: {url}, CC BY-SA 4.0)" if url else body
                slug = re.sub(r"[^a-z0-9]+", "_", f"{title}_{sec_title}".lower()).strip("_")[:60]
                rec_id = f"benchtale_wiki_{art['pageid']}_{idx}_{slug}"
                records.append(make_record(rec_id, "wiki_knowledge", SYSTEM_WIKI, user_prompt, assistant))
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description="Build UTDR-compatible SFT JSONL splits from BenchTale.")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out", type=Path, required=True, help="Output directory for train/validation/test.jsonl")
    parser.add_argument("--val-ratio", type=float, default=0.05)
    parser.add_argument("--test-ratio", type=float, default=0.05)
    parser.add_argument("--max-atif-per-export", type=int, default=80)
    parser.add_argument("--include-tas", action="store_true", help="Include subsampled TAS action-transition examples")
    parser.add_argument("--no-wiki", action="store_true", help="Skip wiki_data/undertale_wiki.jsonl.gz even if present")
    parser.add_argument("--tas-max-samples", type=int, default=5000)
    parser.add_argument("--tas-frames-dir", type=str, default=None, help="Optional image dir to attach frame paths for VLM SFT")
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    all_records: list[dict] = []
    all_records.extend(extract_playlog_examples(repo_root))
    all_records.extend(extract_notes_examples(repo_root))
    all_records.extend(extract_hint_examples(repo_root))
    all_records.extend(extract_atif_examples(repo_root, max_per_export=args.max_atif_per_export))
    all_records.extend(extract_script_examples(repo_root))
    if not args.no_wiki:
        all_records.extend(extract_wiki_examples(repo_root))
    if args.include_tas:
        all_records.extend(extract_tas_examples(repo_root, args.tas_frames_dir, args.tas_max_samples))

    # Deduplicate using the exact normalized digest policy from utdr-dataset-toolkit
    seen_digests: set[str] = set()
    splits: dict[str, list[dict]] = {"train": [], "validation": [], "test": []}
    task_counts: dict[str, int] = {}

    for rec in all_records:
        dig = normalized_digest(rec["messages"])
        if dig in seen_digests:
            continue
        seen_digests.add(dig)
        sp = assign_split(rec["id"], args.val_ratio, args.test_ratio)
        splits[sp].append(rec)
        task_counts[rec["task"]] = task_counts.get(rec["task"], 0) + 1

    args.out.mkdir(parents=True, exist_ok=True)
    for sp, rows in splits.items():
        out_path = args.out / f"{sp}.jsonl"
        with out_path.open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    summary = {
        "total_records": sum(len(v) for v in splits.values()),
        "splits": {k: len(v) for k, v in splits.items()},
        "by_task": task_counts,
        "schema_compatible_with": "cmdr-chara/utdr-dataset-toolkit (chat-example.schema.json, synthetic=false)",
    }
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
