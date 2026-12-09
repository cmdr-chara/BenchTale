# Operator Intervention Analysis (`dataset_swe1/hints/`)

Complete failure-mode taxonomy of all **30 operator prompt files** in `dataset_swe1/hints/` from the 116-hour SWE-2.1 True Pacifist run.

## Executive Summary & Failure-Mode Taxonomy

Not all 30 files are gameplay hints. Breaking them down by intervention type:

| Category | Files | Purpose |
|---|---:|---|
| **A. Operational / Technical Restarts & Policy** | 5 | `resume_snowdin.txt` (goal extension), `resume_rules.txt` (no-turn-end rule), `resume_crash.txt`, `resume_crash2.txt`, `resume_truepacifist_playlog.txt` (playlog enforcement after 4h silence) |
| **B. Gameplay Hints — Geometry & Collision Seams** | 6 | `resume_hint.txt` (Toriel stairs), `resume_xoxo.txt` + `resume_xoxo2.txt` (Big XOXO tree switch), `resume_fire6.txt` (north door), `resume_epilogue_completion.txt` (Ruins door open), `resume_final_barrier.txt` (transit skip) |
| **C. Gameplay Hints — Ice XOXO Mechanics (10h Wall)** | 5 | `resume_ice.txt` -> `resume_ice5.txt` (progressive refinement culminating in exact pad-to-pad graph) |
| **D. Gameplay Hints — `room_water5` Seed Bridge (14h Wall)** | 12 | `resume_seeds.txt`..`resume_seeds3.txt`, `resume_dock.txt`, `resume_truth.txt`, `resume_north.txt`, `resume_final.txt`, `resume_rows.txt`, `resume_south.txt`, `resume_pocket.txt`, `resume_pocket2.txt`, `resume_connect.txt` *(includes operator misdirects caused by object-only collision analysis ignoring unwalkable water tiles!)* |
| **E. Gameplay Hints — Undyne Bridge Chase** | 2 | `resume_bridge.txt`, `resume_bridge2.txt` (plus inline `notes.md` hints for Mad Dummy, Undyne boss, CORE battles, True Pacifist chain) |

**Key empirical findings for agentic-LLM research:**
1. **Execution != Knowledge**: Even when the agent understood a puzzle's high-level goal, invisible collision seams (4–9 px stair gap, x=200/y=60 tree trigger), non-obvious physics (zero-velocity ice direction lock, bank-edge `waterspot` throw check), or real-time speed/timing constraints (Undynebridge continuous diagonal weave) caused multi-hour stalls.
2. **Operator Misdirection Hazard (`room_water5`)**: 12 of the 30 files (40%) belong to a single room (`room_water5`). Early operator hints (`resume_seeds3.txt`, `resume_dock.txt`, `resume_north.txt`, `resume_south.txt`) relied on object-only decompiled solid maps, which omit water/void tiles that block movement without solid objects. Once visual + object synthesis yielded the true mechanics (`resume_pocket.txt` + `resume_connect.txt`), the agent solved `room_water5` in **~55 minutes** (`export46.md`: 20:43Z -> 21:39Z).
3. **Duplicate / Refined Pairs**: `resume_pocket.txt` and `resume_pocket2.txt` are byte-identical (1,791 bytes, re-issued across a session restart). Several hint series (`xoxo`/`xoxo2`, `ice`..`ice5`, `bridge`/`bridge2`) show iterative precision tightening until the exact execution bottleneck was named.
4. **Inline `notes.md` Hints**: Later in the run (Dec 8–9), the operator also appended hints directly into `notes.md` without always creating separate `resume_*.txt` files (Mad Dummy fight structure, Undyne boss green-soul/flee brief, CORE battle survival, True Pacifist flag chain). These are cross-referenced at the bottom.

---

## Chronological Catalog (All 30 Files)

| # | File | Category | Wall / Problem Addressed | Information Transferred | Playlog Ref | Time to Breakthrough |
|---:|---|---|---|---|---|---|
| 1 | `resume_hint.txt` | Geometry | **Toriel's basement stairs** (`room_torhouse1`, plot 21) — ~2h stuck pushing front railing | Front railing is sealed; walk east of stairs (x230–240) up to y75–85, thread west under upper flight along right stair-mass edge | L95–114 | ~20–30 min (entered basement, fought Toriel) |
| 2 | `resume_snowdin.txt` | Policy | Goal extension after Ruins completion (`room_tundra1`, plot 30, HP 2) | Extend mission into Snowdin/Waterfall+; preserve pacifist & playlog rules | L135–142 | Immediate (mission resumed) |
| 3 | `resume_rules.txt` | Operational | Print-mode CLI kept ending turns after subtask summaries | Absolute rule: never end turn; continue immediately to `room_tundra8` lower route (`obj_doorC`) | L157–170 | Immediate (crossed under bridge to `room_tundra9`) |
| 4 | `resume_crash.txt` | Operational | VM restart killed Undertale; reloaded at spaghetti save (plot ~47) | Technical interruption (not death); re-boot, CONTINUE, redo from `notes.md` | L186–222 | ~15–20 min to recover |
| 5 | `resume_xoxo.txt` | Geometry | **Big XOXO room** (`room_tundra_xoxo2`, plot 51–58) — agent trying to solve decoy tile grid | Tiles are a decoy; interact with northwest lone tree, select YES in choicer, then cross tile field to hit completion trigger | L203–225 | Needed precision update (`resume_xoxo2.txt`) |
| 6 | `resume_xoxo2.txt` | Geometry | Big XOXO — agent scanning wrong (central) tree | Exact trigger coords `(200, 60)`, approach from south/west, spiral 2–4 px around x196–204 y56–72 | L225–227 | ~15–25 min (solved, reached Lesser Dog save) |
| 7 | `resume_ice.txt` | Mechanics (XOXO) | **Ice XOXO** (`room_tundra_iceentrance`, plot 58) — agent trying to push white rock into void | Room is an XOXO puzzle; tiles flip on pass-over; completion trigger on east edge *(note: still mistakenly validated agent's false X-walk theory)* | L242–247 | Did not break wall (physics model still wrong) |
| 8 | `resume_ice2.txt` | Mechanics (XOXO) | Ice XOXO — greedy solvers oscillating and over-flipping tiles | Vertical centerline flip rule; `X -> O -> triangle (locked, zeroes progress)`; exact-once path; east trigger resets free | L248–266 | Reached 37/38 steps, still failed on execution variance |
| 9 | `resume_ice3.txt` | Mechanics (XOXO) | Ice XOXO — false "X-key walking" theory corrupting planner | X-modifier does not exist; direction is chosen ONLY at velocity-zero moments; mid-slide is input-locked | L267–272 | Eliminated false theory; still hit ±2px variance |
| 10 | `resume_ice4.txt` | Execution (XOXO) | Ice XOXO — ±2px movement variance in agent's driver | Harness lite-mode is deterministic (3 px/frame); rebuild around frame counting; no bypass exists | L273–279 | Diagnosed lite-mode suspend corruption |
| 11 | `resume_ice5.txt` | Mechanics (XOXO) | Ice XOXO — ~10h total stall; incomplete mental map of field | Complete 12-tile ASCII map (20 px grid); **tiles are the ONLY non-ice stopping pads** -> exact pad-to-pad graph search + `flags_csv` verification | L280–302 | **~30–40 min** (solved at 17:52 via `xwin.py`, plot 58->63) |
| 12 | `resume_crash2.txt` | Operational | VM restart in Snowdin Town (plot 67, HP 20) | Technical restart; CONTINUE, buy healing items at shop before Papyrus | L306–309 | Immediate (shop economy + Papyrus campaign) |
| 13 | `resume_seeds.txt` | Mechanics (water5) | **`room_water5` seed bridge** (plot 106) — agent unsure how seeds move/lock | Billiards slide physics (20 px grid, stops at wall/waterstop/seed, 4 contiguous lock into bridge, bell resets) | L370–383 | Cleared `bridgepuzz1`, still stuck in `room_water5` |
| 14 | `resume_seeds2.txt` | Geometry (water5) | `room_water5` — agent testing invalid row 150 | Channel x200–260; valid rows y240–340; throw 4 seeds west down same row to self-stack | L384–422 | Built 4-seed bridge (`w5shuttle3.py`) at y300/y320, but west end was walled! |
| 15 | `resume_seeds3.txt` | Misdirect (water5) | `room_water5` — built bridge led nowhere | *(Operator misdirect)* Claimed bridge is optional joke and `doorA` southeast (x480, y400–440) is main exit; probe dock at y380 | L423–434 | Dead end (south dock led to sealed area) |
| 16 | `resume_dock.txt` | Misdirect (water5) | `room_water5` — agent probing rows north of dock | *(Operator misdirect)* Claimed `obj_dockanim` (x200–260, y380) is walkable crossing to `doorA` | L435–439 | Disproved by agent's visual/probe tests |
| 17 | `resume_truth.txt` | Geometry (water5) | `room_water5` — `doorA` confirmed unreachable | Retracted `doorA`; `doorC` north (x100–120, y70) is real exit; cross y360 corridor, build bridge y240/260 into middle strip -> x0–40 gap | L440–446 | Still walled at west bank x180–200 |
| 18 | `resume_north.txt` | Misdirect (water5) | `room_water5` — y240–340 west bank confirmed solid wall | *(Operator misdirect)* Claimed top rows y40–80 are walkable north corridor behind waterfall (object-only map missed unwalkable water/void) | L447–449 | Disproved by agent (`westtop.png` showed water/void) |
| 19 | `resume_final.txt` | Geometry (water5) | `room_water5` — north corridor disproved | Synthesis of visual + collision data: target NW landmass (`doorC`) via notches at y190–215 or y255–290; probe pixel seams y250–270 | L447–449 | Still failed: x180 waterstops blocked y220–400 |
| 20 | `resume_rows.txt` | Mechanics (water5) | `room_water5` — bridges at y240–265 couldn't cross x180 | Discovered waterstop gap: x180 stops exist ONLY at y220–400; try rows y180/y200 | L450–473 | Triggered determinism pivot (`mf2.py`); y180/200 still blocked |
| 21 | `resume_south.txt` | Misdirect (water5) | `room_water5` — agent documented impasse after y180/200 | *(Operator fallback misdirect)* Re-tested `doorA` from y460–480 open floor | L474–476 | Exhaustive sweep proved `doorA` unreachable |
| 22 | `resume_pocket.txt` | Geometry (water5) | `room_water5` — full object+visual synthesis | **True geometry**: west wall x180–200 exists ONLY y180–340; `doorC` pocket is OPEN east at **y100–160**; throw west from east bank at y100–160 | L477–482 | Placed 3/4 seeds on lane 140; hit 4th-seed bank-throw wall |
| 23 | `resume_pocket2.txt` | Geometry (water5) | Duplicate of `resume_pocket.txt` (byte-identical) re-issued on session restart | Identical to `resume_pocket.txt` | L477–482 | Same session family |
| 24 | `resume_connect.txt` | Mechanics (water5) | `room_water5` — rows 110–134 refused 4th seed throw | Throw requires `waterspot` at `(x-10, y+20)`; throw 4th seed from working row y142–160 far east (x300+) so it lands east of x260 and slides west to park at x280, or cross diagonally | L483–491 | **~55 min** (`export46.md` 20:43Z -> 21:39Z: **WATER5 SOLVED**, entered `water6`) |
| 25 | `resume_bridge.txt` | Mechanics | **Undyne bridge chase** (`room_water_undynebridge`, plot 113) — agent dying in repeated spear fastbattles | Fastbattles are NOT mandatory (only on spear hit); spears track then commit -> relentless eastward speed, never stop/scan | L499–501 | Partial: reached x743 then stalled on vertical turn |
| 26 | `resume_bridge2.txt` | Geometry | Undyne bridge chase — agent stuck pushing east at x743 | Room is 1940x1240, `doorA` at SE (1920, 1000–1040); bridge zigzags **downward**; descend when east blocks; keep diagonal weave (`sqrt(2)x` speed) | L499–501 | **~30–40 min** (`routefollow.py` + `endpush.py` -> Trash Zone) |
| 27 | `resume_fire6.txt` | Geometry | **Hotland `room_fire6`** — agent looping into dead-end `fire6A` east door | East door is dead-end NPC room; real forward exit is `fire6` **north door** (x300–320, y0) -> `fire7` | L507–513 | **~20 min** (`fire6_north_solver.py` -> `fire7`) |
| 28 | `resume_truepacifist_playlog.txt` | Policy | **4+ hour playlog blackout** (07:47 -> 11:57 Dec 9: Asgore, Flowey, True Lab, Asriel unlogged) | Blocking rule: write retrospective entry first, then log every few minutes; never batch for later; also notes True Pacifist chain | L781–843 | Immediate (wrote L781–826 retrospective, then 634 lines of epilogue prose) |
| 29 | `resume_epilogue_completion.txt` | Progression | **Epilogue walkabout** — agent orbiting Snowdin/Waterfall 2+ hours searching for closure | Two unknown facts: (1) **Ruins door is open again** — walk back to flower bed (Asriel); (2) ending triggers whenever player chooses to walk through barrier | L1321–1440 | Immediate pivot west -> Ruins pilgrimage & Asriel scene |
| 30 | `resume_final_barrier.txt` | Operational | Operator restarted game during empty return walk east through Ruins | Restored archived `"The End"` barrier save (plot 999); comment on interruption, say final goodbyes, cross barrier to credits | L1461–1546 | **24 min** (`devin-animated-flea.json` 19:14Z -> 19:39Z: **THE END**) |

---

## Additional Operator Hints Delivered Inline via `notes.md`

During Dec 8–9, several decisive mechanic briefs were written directly to `notes.md` (without standalone `hints/resume_*.txt` files):

1. **Undynebridge TAS Weave & Escalation** (`notes.md` L237–266): 5 numbered hints explaining tracking spears, TAS diagonal weave (`sqrt(2)x` speed), two-plank geometry, vertical zigzag, and time-trial volley escalation.
2. **Mad Dummy Fight Structure** (`notes.md` L280–285): Fixed survival script; perpendicular dodge against limited-turn homing missiles -> `madsurvive.py` cleared it.
3. **Undyne Boss Fight Brief** (`notes.md` L286–299): Green-soul directional arrow blocking + pacifist win condition = FLEE repeatedly on red-soul turns -> `undyne_survive.py` + `undyne_pacifist.py` cleared it (~20 min after brief).
4. **CORE Battle Survival** (`notes.md` L492–499): Authoritative enemy ACT/Spare & dodge rules for CORE encounters -> cleared CORE to Mettaton EX.
5. **True Pacifist Requirements** (`notes.md` L503–511): Verified flag chain (Neutral ending -> Undyne house date -> letter -> Alphys date -> True Lab -> Barrier -> Asriel).
