# Harness timing model and the typewriter artifact

Post-mortem of the glm-5.3-flash 3000-step stall (plot frozen at 4.5 for
1760 steps), verified by manual quantized-input testing on 2026-12-02.

## What is NOT a harness bug (verified empirically)

- **Movement**: continuous holds move exactly 3px/frame; 1-frame taps give
  clean 3px precision. No dropped or doubled movement input.
- **Lever interaction**: plotswitch2 in room_ruins3 was pulled manually with
  quantized input (plot 4.5 -> 5, spikes retract). The interact window is
  tight (~6-9px vertical for the up-facing collision rectangle, per
  `obj_mainchara` user event 0 geometry) but reachable in a few 3px taps.
- **Toriel battle**: won end-to-end via MERCY -> Spare x7 with crude menu
  navigation and zero deliberate dodging. Her flames deliberately miss at
  low HP (hp floored at 2 across rounds 1-6), so the fight tests persistence
  and menu navigation, not reflexes.

## The real artifact: frame-driven time vs input windows

In lite mode the game is suspended between steps; game time only passes
while input is being applied (`hold_frames` + settle). But several game
mechanics are driven by real-time frames, not by input:

- the typewriter (`obj_base_writer`): `alarm[0]` types 1-2 chars every
  `textspeed` frames. Pressing z mid-typing does **nothing** — no skip
  exists even for human players. z only advances a line once it has fully
  typed (`halt == 1`), via `control_check_pressed(0)` -> `event_user(0)`.
- bullet phases in battle: fixed-duration attack patterns (~450-600 frames
  per Toriel round).
- cutscene timers.

Consequence: a line of dialogue costing a human 2 free seconds of passive
waiting cost the model 10-15 steps; Toriel's ~15-line ruins3 lecture cost
150-200 steps; her whole battle costs 350-400 steps even with perfect play.
Models cannot distinguish "text is typing, wait" from "input was lost", so
they mash z (wasted edges), move, and re-trigger the dialogue — the loop
observed in both landmark runs.

## The fix: `--step-frames` time quantum

`UndertaleEnv(step_frames=N)` / `run_eval.py --step-frames N` sets a minimum
of N game frames per step. Keys are still held exactly `hold_frames`; the
remaining frames are passive game time after release, so input timing and
edge semantics are unchanged. 30 frames ~= 1 second of game time per step.

Open design question (deferred): adaptive quantum — high in overworld /
dialogue, low in battle (detectable via `in_battle`) — vs teaching the cost
model in the system prompt and letting the agent choose `hold_frames`
per step, which it already can. The floor is a safety net either way.
