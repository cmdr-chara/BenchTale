# BenchTale Success Trajectories — Dataset v1

Purpose: filtered successful-problem-solving data from the SWE-2.1 agentic Undertale run,
for future fine-tuning / behavior cloning / few-shot prompting experiments.

## Contents

- `playlog.md` — the model's own narrative log with psychological reasoning ("why") for every major decision. Richest source: decision-level reasoning in natural language, human-like.
- `notes.md` — the model's persistent memory file: every mechanic it discovered empirically, written in its own words. This is what "learned knowledge" looks like for an agent.
- `watchlog.txt` — minute-resolution room/plot/hp state timeline (covers the Snowdin/Waterfall period).
- `progression_timeline.json` — parsed state-transition events (272 events, 38 plot changes).

## Success episodes to extract (curated index)

| episode | wall time | key insight | evidence |
|---|---|---|---|
| Flowey dodge at 1hp | ~15min | dodged everything at 1hp on first encounter | playlog early |
| leaf puzzle solved via diagonal physics | ~40min | diagonal movement breaks the fall cycle | playlog |
| rock puzzle | ~30min | systematic push-scan | playlog |
| Napstablook pacifist pass | ~20min | ACT nonlethal sequence | playlog |
| rotation-switch maze (hardest ruins puzzle) | ~80min | hidden switches behind pillars found by systematic testing | playlog |
| Toriel pacifist win | 3 attempts | logged bullet positions frame-by-frame into jsonl, learned patterns, 25 consecutive Spare at 2hp | playlog + notes |
| ice XOXO (10h wall) | ~10h | lite-mode suspend corrupts input timing — real-time mode + flags_csv closed-loop verification | notes.md |
| Greater Dog pacifist | ~4 deaths | ACT sequence discovered empirically | playlog |
| Papyrus skip via capture-loop | ~5 captures | discovered vanilla mercy-skip by persistence | playlog |
| waterfall dark maze | ~40min | right-hand-rule solver implemented in code | playlog |

## Failure-mode data (equally valuable for training negative examples / reward modeling)

- water5 seed-bridge puzzle: 12+ hours, still unsolved at extraction time. Rich data on hypothesis
  formation, false theories, operator-hint response. NOT a success trajectory — filter out or label.
- deaths: 23 total gameovers (mostly Toriel x2, Greater Dog x4, waterfall encounter deaths)

## Usage notes

- The playlog "why" entries are the fine-tuning gold: psychologically-motivated decision reasoning.
- notes.md knowledge entries are validated by subsequent successful reuse — redos cost 20-30x less time.
- For behavior cloning: pair playlog narrative segments with the watchlog state transitions by timestamp.
- The VLM-tier runs (eval outputs, runs/dssolo*/glm*) contain per-step JSON with `why` fields — smaller
  but more granular; mostly failure trajectories.
