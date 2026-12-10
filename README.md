<p align="center"><img src="docs/logo.png" alt="BenchTale" width="600"></p>

# BenchTale

A benchmark where an AI model must finish **Undertale** — or at least the **Ruins** — by playing the real game.

> **2026-12-09 — the benchmark's namesake run is complete.** `cognition/swe-2-1` (agentic tier) finished Undertale's **True Pacifist** ending: **plot 999, THE END, LV1, zero kills**, ~116 hours wall time over 5 days — no walkthroughs, no wiki, vision + key injection only. It wrote a continuous psychological diary the whole way (55k words), and the full dataset — playlog, timeline alignment, 579 self-written control scripts, hint/failure taxonomy, exports, saves — is in [`dataset_swe1/`](dataset_swe1/). Full story below.

Unlike screenshot-and-keyboard harnesses, BenchTale patches `data.win` with [UndertaleModTool CLI](https://github.com/UnderminersTeam/UndertaleModTool) to inject a bridge *inside* the game. Each frame the game writes structured state (room, position, HP, LV, EXP, plot, flags, dialogue text, battle info) to disk and reads the desired key state back — turning Undertale into a Gymnasium environment.

![Real Undertale, Ruins entrance, driven by the bench bridge](docs/screens_ruins.png)

## Modes

- **real-time** — the game runs normally; the agent must act fast enough (hard mode, includes bullet-hell dodging).
- **lite** — between agent decisions the Windows process is suspended (`NtSuspendProcess`), so a slow VLM gets a true pause. The score records which mode was used.

## Layout

```
patches/    UndertaleModTool .csx script that injects obj_bench_bridge into data.win
env/        Python Gymnasium environment (screenshot + state obs, key-state actions)
eval/       Agent runner (scripted + VLM), milestone scoring for every region, step recording
leaderboard/ Result schema and submitted runs
scripts/    fetch_utmt.ps1 / patch_datawin.ps1 helpers
docs/       DESIGN.md — architecture, metrics, related work
```

## Setup (Windows)

1. Own a legal copy of Undertale (Steam). Nothing game-related is redistributed by this repo — the patch is applied to *your* `data.win`.
2. Install Python 3.11+ and `pip install -r requirements.txt`.
3. `scripts\fetch_utmt.ps1` — downloads UndertaleModTool CLI into `tools/`.
4. `scripts\patch_datawin.ps1 -GameDir "C:\...\Steam\steamapps\common\Undertale"` — produces `data_bench.win` next to `data.win` (original untouched).
5. Launch: `UNDERTALE.exe -game data_bench.win` (files land in `%LOCALAPPDATA%\UNDERTALE\bench_*`).

   Status: verified end-to-end on the real game — intro, naming, overworld movement, item pickup, choicer dialogues, a real random encounter (FIGHT timed hit + MERCY spare), and the Ruins exit door -> `room_tundra1`.

   Steam's `steam_api.dll` forces a restart through the Steam client when launched directly. Two options: rename `steam_api.dll` in the game dir (Undertale runs fine without it — this is what the eval scripts assume), or leave it and add `-game data_bench.win` in Steam → Properties → Launch Options and press Play (warns if your account is in use elsewhere).
6. `python eval/run_eval.py --agent scripted` for a smoke run. `python eval/play.py` is an interactive driver; `eval/playbook.py` (tap/hold/goto/shot helpers) is what real sessions use to drive the game. `ipc.goto_room("room_ruins7")` teleports for testing — scripted fights still need real progression.

## Scoring

`run_eval` scores every calibrated milestone across the whole game — Ruins (12+10), Snowdin (13+22), Waterfall (13+29), Hotland+CORE (13+25), New Home→endings (8+27), main-path plus optional/exploration ids — and classifies the route (neutral / pacifist / true pacifist / genocide) from flag state. Results land in `runs/<name>/result.json` with per-region breakdown, first-hit frames and measured token usage.

## VLM agent

`--agent vlm` drives the game with a vision-language model: each step sends the screenshot + pruned game state to a chat-completions endpoint and injects the returned keys. Every decision must carry a psychological `why` (human-style inner monologue), which is logged into `steps.jsonl`.

```
UBENCH_PROVIDER=openai   UBENCH_API_BASE=https://api.openai.com/v1
UBENCH_API_KEY=...       UBENCH_MODEL=gpt-4o
python eval/run_eval.py --agent vlm --mode lite --obs-mode full \
  --steps 3000 --step-frames 30 --battle-step-frames 6 --out runs/gpt4o_run
```

`UBENCH_PROVIDER=anthropic` + `UBENCH_API_BASE=https://api.anthropic.com` works the same.

`--obs-mode` picks the difficulty tier, recorded in `result.json` for leaderboard comparability: `full` (screenshot + engine state, the default), `vision` (pixels only — VideoGameBench tier), `state` (textual state dump only — BALROG-text tier).

### Harness v2 — what the agent gets

- **Cost-model prompt**: the system prompt explains the benchmark's time rules — the game freezes between turns, movement is continuous per held frame, typewriter dialogue types in real time and cannot be skipped. Without this, models burn hundreds of steps mashing confirm into half-typed lines.
- **Step quantum**: `--step-frames 30` outside battle (~1s of game time per step); in battle the quantum drops to `--battle-step-frames 6` *only while there is something to dodge* (myfight=1 or live bullets) — menu/ACT phases use the cheap overworld quantum.
- **Persistent notepad**: the model can rewrite a `notes` field every turn; it survives outside the 8-turn episodic memory window (`UBENCH_MEMORY`).
- **Visual memory (pins)**: `"pin": "<label>"` saves the current screenshot; up to 4 pinned screenshots (`UBENCH_MAX_PINS`) are re-attached to every future prompt — the cure for spatial mislocalization, since puzzle patterns and object positions are re-inspectable instead of described in words.
- **Interactable coordinates**: the bridge exports `objs` — exact positions of levers, save points, doors and signs in the current room. This is perception, not walkthrough data: a human player *sees* where the lever is; a VLM estimates it with ~40px of error against 9-15px interaction windows.
- **Zoom**: `"zoom": true` requests a full-resolution screenshot next turn (default is downscaled for speed).
- **Wall-clock compression**: `UBENCH_GAME_SPEED=90` triples the game clock — everything in GameMaker is frame-driven, so step economics are unchanged while real time per run shrinks 3x.
- **`UBENCH_REASONING_EFFORT=low`**: supported providers only; cuts reasoning-token latency ~3x. Recorded in leaderboard entries — low measures gut play, default measures deliberate play, and the two tiers are not comparable.
- **Token accounting**: per-step usage in `steps.jsonl`, cumulative in `result.json`. Cost on the leaderboard is measured, not estimated.

`tools/checkpoint.py` snapshots/restores the game's own save files for failure analysis (`save`/`load`/`list`). Checkpoint-booted runs are declared as such and are not comparable to full-boot scored runs.

### Recorded results

| model | steps | score | max plot | outcome |
|---|---|---|---|---|
| **cognition/swe-2-1** (agentic tier) | — | **TRUE PACIFIST COMPLETE** | **999 — THE END** | finished the entire game 2026-12-09: LV1, zero kills, true pacifist ending incl. Asriel fight, epilogue and credits. ~116h over 5 days, ~30 operator hints at hard execution walls. Full dataset in [`dataset_swe1/`](dataset_swe1/) |
| deepseek-v4.1-flash | 3000 | **0.0877** | **9.8** | the reference frontier: first model ever to break the 4.5→5 lever wall (step 754). Completed Toriel's escort, the dummy and independence; died 3 times to random encounters, then showed emergent item use (ate Monster Candy at 1hp) and deliberate MERCY/Spare/Flee play. Finally stalled ~1300 steps in the leaf-pattern puzzle room — the memory-puzzle the benchmark was designed around |
| z-ai/glm-5.3-flash | 2915 | 0.0526 | 4.5 | clean full-boot run: pulled the first lever (step 1369), never the second — knows it exists (writes it in the notepad) but mislocalizes it ~40px against a 9-15px interaction window, sweeps empty air, concludes it doesn't exist. Three independent glm runs died at the same wall with the same signature |
| inclusionai/ling-3.1-flash | — | unrunnable | — | two independent blocks: no vision through the provider in any format, and empty completions against the real system prompt (35-90s of reasoning, zero output). Documented as incompatible, not incompetent |

The deepseek run is the reference measurement. Everything before it measured a broken harness as much as the model: OS-level key injection raced the suspend/resume cycle (dropped edges), the typewriter tax burned hundreds of steps, 8-turn memory reset the mental map every room transition. Each artifact was found by watching models fail, fixed, and re-tested — the harness-v2 section above is the scar tissue. What remains is attributable to the models alone, which is the point of the benchmark.

Failures are results: a model that cannot pass the naming screen, cannot perceive a lever, or cannot emit text at all is a measurement, not a bug. Full per-run analysis lives in `leaderboard/`.

![The naming grid — the screen where the first run scored 0.0](docs/screens_namegrid.png)

## Legal

Undertale is © Toby Fox. This repo contains only patch/instrumentation code; it neither ships nor downloads game assets. The patched `data_bench.win` never leaves your machine.
