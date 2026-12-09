# BenchTale Datasets Index

Overview of all machine-learning and agent-research datasets tracked in this repository.

## Dataset Components

| Dataset | Path | Scope | Size (in git) | Key Research Uses |
|---|---|---|---|---|
| **SWE-2.1 True Pacifist Full Run** | [`dataset_swe1/`](dataset_swe1/README.md) | Complete 116h True Pacifist playthrough (LV1, 0 kills, plot 0 -> 999, THE END) | ~5.9 MB | Narration-augmented training, failure-mode taxonomy, code-as-policy motor control, agentic token economics |
| **Snowdin–Waterfall Progression Telemetry** | [`dataset_v1/`](dataset_v1/DATASET.md) | Early/mid-run telemetry snapshot (`watchlog.txt`, 272-event `progression_timeline.json`, early `playlog.md`/`notes.md`) | ~195 KB | Fine-grained room/plot state transition alignment (Dec 6–7 Snowdin & Waterfall window) |
| **True Pacifist TAS Expert Policy** | [`tas_data/`](tas_data/README.md) | Frame-perfect LucasWills True Pacifist TAS (144,129 frames @ 30 fps, 1:20:04) | ~12.4 MB | Behavior cloning target distribution, frame-to-action alignment, expert reference trajectories |
| **Leaderboard / Ruins Baseline** | [`leaderboard/`](leaderboard/) | Structured benchmark result JSONs (e.g. `swe-2-1_agentic_devincli_ruinscomplete_2026-12-05.json`) | ~15 KB | Quantitative benchmark comparison across runs/models |

## Key Entry Points for ML Researchers

### 1. `dataset_swe1/` (Primary Full-Run Artifact)
- **Narrative & State Alignment**: [`dataset_swe1/timeline.csv`](dataset_swe1/timeline.csv) & [`dataset_swe1/timeline.md`](dataset_swe1/timeline.md) map all 1,546 lines of [`playlog.md`](dataset_swe1/playlog.md) to UTC wall-clock times and `(room, plot)` milestones.
- **Executable Motor Cortex**: [`dataset_swe1/scripts/INDEX.md`](dataset_swe1/scripts/INDEX.md) classifies all 579 Python control scripts (44,256 lines) into 11 functional families, distinguishing final working controllers from iterative probes.
- **Failure-Mode Taxonomy**: [`dataset_swe1/hints/ANALYSIS.md`](dataset_swe1/hints/ANALYSIS.md) catalogs all 30 operator prompts (`resume_*.txt`), what wall each addressed, operator misdirects (`room_water5`), and time to breakthrough.
- **Reasoning Traces (ATIF v1.7)**: [`dataset_swe1/exports/FORMAT.md`](dataset_swe1/exports/FORMAT.md) documents the 8 full session trajectories (725 agent steps, 72.5M prompt tokens, 96.4% cache hit rate).
- **Machine-Readable Stats**: [`dataset_swe1/metadata.json`](dataset_swe1/metadata.json) provides verified counts, byte sizes, SHA-256 hashes of immutable artifacts, export token totals, and `file0` checkpoint metadata.
- **UTDR-Toolkit SFT Converter**: [`scripts/build_utdr_sft.py`](scripts/build_utdr_sft.py) exports `dataset_swe1` (+ optional subsampled `tas_data`) into `train.jsonl`/`validation.jsonl`/`test.jsonl` matching the `cmdr-chara/utdr-dataset-toolkit` `chat-example.schema.json` format with normalized cross-split deduplication.

### 2. `tas_data/` (Expert Action Distribution — 5 TASVideos Runs, 1.20M Frames)
- [`tas_data/catalog.json`](tas_data/catalog.json) & `tas_data/movies/*_actions.csv.gz` — 5 published TASVideos runs totaling **1,200,926 frames** across True Pacifist (`4043M`), True Pacifist Glitchless (`6509M`), Neutral (`4539M`), Genocide (`6965M`), and All Major Endings (`5745M`), with archive.org & YouTube encode links.
- [`tas_data/dataset/labels.csv`](tas_data/dataset/labels.csv) — 144,129 frame-aligned rows (`frame,video_idx,L,U,R,D,z,x,c,enter,shift,ctrl`); exact column schema & key frequencies documented in [`tas_data/README.md`](tas_data/README.md).
- [`tas_data/tpe_actions.npz`](tas_data/tpe_actions.npz) + [`tas_data/align_index.npy`](tas_data/align_index.npy) + [`tas_data/pts.npy`](tas_data/pts.npy) — NumPy-ready arrays for on-demand video decoding from `tpe_encode.mkv`.
- [`scripts/extract_tas_frames.py`](scripts/extract_tas_frames.py) — extracts only the JPEGs referenced by an SFT JSONL split or action-change frames from any downloaded encode.
- [`scripts/train_qwen3vl_t4.py`](scripts/train_qwen3vl_t4.py) — T4 16 GB QLoRA SFT trainer for `Qwen3-VL-4B/8B-Instruct` merging BenchTale SFT JSONL with private `utdr-dataset-toolkit` splits.

### 3. Cross-Dataset Alignment
- Join `dataset_swe1` narrative/scripts with `tas_data` expert trajectories via canonical `(room, plot)` milestones defined in `eval/*_milestones.py` and `docs/ROUTES.md` (not raw wall-clock time, since SWE-2.1 took ~116h wall / 34.5h in-game vs 1.33h TAS).
- Note that `dataset_swe1/playlog.md` and `dataset_swe1/notes.md` are **immutable raw artifacts**; lines 781–826 of `playlog.md` are a retrospective reconstruction of the Dec 9 `07:47–11:57Z` endgame window.

## Excluded Bulk Binary Data

Kept out of git to preserve repository usability:
- ~9,500 SWE-2.1 gameplay screenshots (~342 MB)
- `tas_data/dataset/frames/` (144,129 JPEGs, ~1.9 GB) and `tas_data/tpe_encode.mkv` (365 MB; reproducible via download link in `tas_data/README.md`)
