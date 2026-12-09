# dataset_swe1 — SWE-2.1 True Pacifist full-run dataset

The complete artifact set of the first LLM agent to finish **Undertale True Pacifist** end to end:
Devin CLI + SWE-2.1, playing the real game through the BenchTale harness (vision + structured state + key injection),
unlimited time, operator hints on stalls only.

**Result: THE END reached 2026-12-09 ~19:39 — LV1, kills 0, perfect pacifist, all true-ending content including the Asriel flower-bed scene.**

## Run statistics

| metric | value |
|---|---|
| total wall time | ~116 h (2026-12-04 22:50 → 2026-12-09 19:39) |
| in-game playtime | ~34 h at credits (save timer), rest = deaths/reboots/planning |
| kills | 0 — full pacifist |
| LV at end | 1 |
| CLI sessions | 64 (kill+relaunch cycle per hint/hang) |
| operator hint interventions | ~11 major (fire6 doors, undynebridge set, mad dummy, undyne boss, CORE battle mechanics, true-pacifist chain, epilogue completion, final barrier reload) |
| playlog | 1,546 lines / 327 KB — continuous psychological narrative |
| knowledge base | notes.md final 120 KB + 288 KB pre-compaction backup |

## Layout

- `playlog.md` — the crown jewel: the model's psychological diary of the entire run.
  Every significant decision with its emotional *why* (fear, regret, overthinking, tenderness).
  Written in first person as a human player would narrate it. The epilogue chapters
  (post-Asriel walkabout, flower-bed scene, barrier crossing, credits) are the densest writing.
- `notes.md` — final operational knowledge base the model carried across sessions
  (harness protocol, battle mechanics, room geography, item economy). Grown organically over 116h.
- `notes_backup_2026-12-08.md` — the full 1,824-line pre-compaction knowledge base (raw empirics).
- `hints/` — the exact operator intervention prompts (30 files). These document where the model
  stalled and what minimal information broke the wall. Key research artifact: every wall was
  *execution*, never knowledge — and fell within 20-40 min of a targeted hint.
- `exports/` — CLI session exports with full reasoning traces (6 markdown exports + 2 JSON sessions).
  Note: exports write only on clean CLI exit; most sessions were killed, so this is a survivorship-biased sample.
  export53 measured: 131 steps, 15.3M prompt tokens, avg 117K/step, 98% cached.
- `saves/` — game save backups at key checkpoints, including `file0_theend_postasriel_backup`
  (the epilogue save at the barrier, LV1 plot999 kills0).
- `scripts/` — all 579 automation scripts the model wrote for itself (1.67 MB):
  vision-driven key injection, dodging autopilots, maze solvers, battle routines.
  `undyne_survive.py`, `asriel_auto.py`, `epilogue.py`, `hotnav.py` are representative.
  This is the executable motor-cortex of the run — the answer to "knowledge ≠ execution".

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
