#!/usr/bin/env python3
"""Selectively extract only the video frames referenced by a BenchTale SFT JSONL split.

Avoids extracting 134k+ JPEGs (~1.9 GB) when you only need the subsampled frames
referenced by `scripts/build_utdr_sft.py --include-tas`.

Also supports extracting aligned frames for any run in `tas_data/catalog.json`
once its archive.org encode is downloaded locally.

Usage:
  # Extract only frames referenced in out/utdr_sft/{train,validation,test}.jsonl
  python scripts/extract_tas_frames.py \
    --video tas_data/tpe_encode.mkv \
    --sft-dir out/utdr_sft \
    --out-dir tas_data/dataset/frames

  # Or extract every N-th action-change frame from any catalog run (e.g. 6509M glitchless)
  python scripts/extract_tas_frames.py \
    --video undertale-tas-pacifist_glitchless.mp4 \
    --actions tas_data/movies/tpe_glitchless_6509M_actions.csv.gz \
    --offset-sec 2.133 \
    --max-frames 4000 \
    --out-dir tas_data/dataset/frames_6509M
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
from pathlib import Path


def collect_indices_from_sft(sft_dir: Path) -> set[int]:
    indices: set[int] = set()
    num_re = re.compile(r"(\d+)\.(?:jpg|jpeg|png)$", re.I)
    for split in ("train.jsonl", "validation.jsonl", "test.jsonl"):
        p = sft_dir / split
        if not p.is_file():
            continue
        with p.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                for img in row.get("images") or []:
                    m = num_re.search(str(img))
                    if m:
                        indices.add(int(m.group(1)))
    return indices


def collect_indices_from_actions(actions_path: Path, video_fps: float, offset_sec: float, max_frames: int) -> set[int]:
    opener = gzip.open if actions_path.suffix == ".gz" else open
    changes: list[int] = []
    prev = None
    with opener(actions_path, "rt", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            act = tuple(row[k] for k in ("L", "U", "R", "D", "z", "x", "c", "enter", "shift", "ctrl"))
            fr = int(row["frame"])
            if prev is not None and act != prev:
                vidx = int(round((offset_sec + fr / 30.0) * video_fps))
                if vidx >= 0:
                    changes.append(vidx)
            prev = act
    stride = max(1, len(changes) // max_frames) if max_frames > 0 else 1
    return set(changes[::stride][:max_frames])


def main() -> int:
    parser = argparse.ArgumentParser(description="Selectively extract TAS video frames to JPEG.")
    parser.add_argument("--video", type=Path, required=True, help="Local path to archive.org MKV/MP4 encode")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for 6-digit JPEGs")
    parser.add_argument("--sft-dir", type=Path, default=None, help="Directory with train/validation/test.jsonl")
    parser.add_argument("--actions", type=Path, default=None, help="Optional tas_data/movies/*_actions.csv.gz")
    parser.add_argument("--offset-sec", type=float, default=2.133, help="Intro slate offset before frame 0 (seconds)")
    parser.add_argument("--max-frames", type=int, default=5000)
    parser.add_argument("--resize", type=str, default="320x240", help="Target WxH (e.g. 320x240, or 'native')")
    parser.add_argument("--jpeg-quality", type=int, default=90)
    args = parser.parse_args()

    try:
        import cv2  # type: ignore
    except ImportError:
        raise SystemExit("OpenCV is required: pip install opencv-python-headless")

    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened():
        raise SystemExit(f"Cannot open video: {args.video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    wanted: set[int] = set()
    if args.sft_dir:
        wanted |= collect_indices_from_sft(args.sft_dir)
    if args.actions:
        wanted |= collect_indices_from_actions(args.actions, fps, args.offset_sec, args.max_frames)
    if not wanted:
        raise SystemExit("No frame indices collected (pass --sft-dir and/or --actions).")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    target_wh = None
    if args.resize.lower() != "native":
        w, h = args.resize.lower().split("x")
        target_wh = (int(w), int(h))

    max_idx = max(wanted)
    extracted = 0
    idx = 0
    while idx <= max_idx:
        ok = cap.grab()
        if not ok:
            break
        if idx in wanted:
            ok_ret, frame = cap.retrieve()
            if ok_ret and frame is not None:
                if target_wh:
                    frame = cv2.resize(frame, target_wh, interpolation=cv2.INTER_AREA)
                out_file = args.out_dir / f"{idx:06d}.jpg"
                cv2.imwrite(str(out_file), frame, [int(cv2.IMWRITE_JPEG_QUALITY), args.jpeg_quality])
                extracted += 1
        idx += 1

    cap.release()
    print(f"Extracted {extracted}/{len(wanted)} frames from {args.video.name} into {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
