# dataset_swe1 — SWE-2.1 True Pacifist full-run dataset

The complete artifact set of the first LLM agent to finish **Undertale True Pacifist** end to end:
Devin CLI + SWE-2.1, playing the real game through the BenchTale harness (vision + structured state + key injection),
unlimited time, operator hints on stalls only.

**Result: THE END reached 2026-12-09 ~19:39 — LV1, kills 0, perfect pacifist, all true-ending content including the Asriel flower-bed scene.**

## Run statistics

| metric | value |
|---|---|
| total wall time | ~116 h (2026-12-04 22:50 → 2026-12-09 19:39) |
| in-game playtime | 34.46 h at barrier save (124,060 s save timer), rest = deaths/reboots/planning |
| kills | 0 — full pacifist |
| LV at end | 1 |
| CLI sessions | 64 (kill+relaunch cycle per hint/hang) |
| operator hint interventions | 30 prompt files in `hints/` (~11 major walls incl. Toriel stairs, Big XOXO, Ice XOXO, `water5` seed bridge, `undynebridge`, `fire6`, epilogue/barrier + inline `notes.md` briefs for Mad Dummy, Undyne boss, CORE, True Pacifist chain); see [`hints/ANALYSIS.md`](hints/ANALYSIS.md) |
| playlog | 1,546 lines / 328 KB (320.5 KiB) — continuous psychological narrative |
| knowledge base | `notes.md` final 600 lines / 120 KB (117.7 KiB) + 1,824 lines / 289 KB (282.1 KiB) pre-compaction backup |

## Layout

- `playlog.md` — the crown jewel: the model's psychological diary of the entire run.
  Every significant decision with its emotional *why* (fear, regret, overthinking, tenderness).
  Written in first person as a human player would narrate it. The epilogue chapters
  (post-Asriel walkabout, flower-bed scene, barrier crossing, credits) are the densest writing.
- `timeline.csv` & `timeline.md` — wall-clock UTC and `(room, plot)` alignment for all 43 major sections of `playlog.md`, anchored to ATIF exports, `watchlog.txt`, `progression_timeline.json`, save timers, and git history.
- `notes.md` — final operational knowledge base the model carried across sessions
  (harness protocol, battle mechanics, room geography, item economy). Grown organically over 116h.
- `notes_backup_2026-12-08.md` — the full 1,824-line pre-compaction knowledge base (raw empirics).
- `hints/` — the exact operator intervention prompts (30 `resume_*.txt` files + [`ANALYSIS.md`](hints/ANALYSIS.md)).
  These document where the model stalled, including operator misdirects during `room_water5`, and what minimal information broke each wall.
- `exports/` — 8 CLI session exports with full reasoning traces (3.42 MB total, 725 agent steps / 876 total steps, 72.5M prompt tokens).
  All 8 files are valid **ATIF-v1.7 JSON** (the 6 `export*.md` files carry a `.md` extension from CLI export but contain JSON — see [`exports/FORMAT.md`](exports/FORMAT.md)).
  Note: exports write only on clean CLI exit; most sessions were killed, so this is a survivorship-biased sample.
  `export53.md` measured: 131 agent steps (157 total), 15.3M prompt tokens, avg 117K/agent step, 98.2% cached.
- `saves/` — game save backups at 7 key checkpoints (`file0_*` + 4 `undertale*.ini` + 1 screenshot `undertale_end_start.png`), including `file0_theend_postasriel_backup`
  (the epilogue save at the barrier, LV1 plot999 kills0, 34.46h save timer).
- `scripts/` — all 579 automation scripts the model wrote for itself (44,256 lines, 1.70 MB / 1.62 MiB):
  vision-driven key injection, dodging autopilots, maze solvers, battle routines. See [`scripts/INDEX.md`](scripts/INDEX.md) for the full 11-family catalog.
  `undyne_survive.py`, `asriel_auto.py`, `epilogue2.py`, `hotnav.py` are representative.
  This is the executable motor-cortex of the run — the answer to "knowledge ≠ execution".
- `metadata.json` — machine-readable summary of counts, byte sizes, export token stats, save checkpoints, and file hashes/paths.

## What this dataset is for

1. **Behavior cloning / narration-augmented training** — playlog + screenshots (not included, see below)
   give (situation, action, emotional-why) triples unlike anything in game AI literature.
2. **Failure-mode research on agentic LLMs** — where exactly does a strong model lose 10-14 h
   (ice XOXO, seed bridge, undyne bridge), and what does the repair cost?
3. **Token-economics of agentic loops** — the cost structure of play-via-LLM-loop.
4. Companion to `tas_data/` (frame-perfect TAS inputs + labels) — the expert-policy target distribution.

## Not included

- ~9,500 gameplay screenshots (342 MB) — bulk vision data, kept out of git; available on request.
- `tas_data/dataset/frames/` (144,129 JPEGs ~1.9 GB) — same; `labels.csv` + inputs ARE in the repo.
