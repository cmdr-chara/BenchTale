# `dataset_swe1/scripts/` Index — Executable Motor Cortex (579 Scripts)

All **579 Python scripts** (**44,256 lines**, **1.70 MB**) written autonomously by SWE-2.1 during the 116-hour True Pacifist run.

Scripts are grouped into 11 functional families. Within each family, **Representative / Final Working** scripts are highlighted with descriptions verified from source code, followed by scripts referenced in `notes.md`/`playlog.md` and a collapsible full inventory of iterative/abandoned scripts (useful for studying code-iteration dynamics during the 10h Ice XOXO and 14h `room_water5` walls).

## Summary by Family

| Family | Scripts | Total Lines | Key Final / Working Scripts |
|---|---:|---:|---|
| 1. Core Harness, Driver & Recovery Libraries | 34 | 2,583 | `battlectl.py`, `drv.py`, `epi_ctl.py`, `forward.py`, `heal.py` |
| 2. Shop, Healing & Inventory Economy | 13 | 412 | `xshop5.py` |
| 3. Ruins Puzzles & Toriel Boss | 23 | 1,488 | `basement_run2.py`, `ruins12_maze.py`, `toriel_spare_loop2.py` |
| 4. Snowdin Forest & Ice XOXO Puzzle (10h Wall) | 139 | 11,433 | `tscan2.py`, `xwin.py` |
| 5. Snowdin Bosses: Dogi, Greater Dog & Papyrus | 60 | 5,792 | `dodgesmart.py`, `xfinal_fight.py`, `xgd.py`, `xmaster.py` |
| 6. Waterfall Navigation & room_water5 Seed Bridge (14h Wall) | 106 | 9,436 | `finish6.py`, `finish_doorc.py`, `lane140c.py`, `mf2.py`, `w12run.py` |
| 7. Undyne Bridge Chase, Mad Dummy & Undyne Boss | 35 | 3,828 | `endpush.py`, `madsurvive.py`, `routefollow.py`, `undyne_pacifist.py`, `undyne_survive.py` |
| 8. Hotland Navigation, Vents, Quiz/Cooking & Muffet | 39 | 2,640 | `fire6_north_solver.py`, `muffet_cv2.py` |
| 9. CORE Puzzles, Laser Walls & Mettaton EX | 48 | 2,887 | `knight.py`, `lasercross.py`, `laserfast.py`, `mett_ex_auto.py` |
| 10. Endgame: Asgore, Omega Flowey, True Lab, Asriel & Epilogue | 23 | 1,509 | `asgore_lastcut_driver.py`, `asgore_loop.py`, `asriel_auto.py`, `asriel_final.py`, `epilogue2.py` |
| 11. General Probes, Diagnostics & One-Off Experiments | 59 | 2,248 | *(diagnostics/probes)* |

## Detailed Catalog

### 1. Core Harness, Driver & Recovery Libraries (34 scripts, 2,583 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `battlectl.py` | **FINAL** | 257 | Live-observation battle menu navigation (FIGHT/ACT/ITEM/MERCY) |
| `drv.py` | **FINAL** | 93 | Core Win32 SendInput + BridgeIPC game driver used across Snowdin/Waterfall/Hotland/Endgame |
| `epi_ctl.py` | **FINAL** | 41 | Single-owner bounded epilogue movement helper |
| `forward.py` | **FINAL** | 87 | Generic east-marching room explorer with handler delegation |
| `heal.py` | **FINAL** | 47 | Pixel-verified overworld menu healing (Cinnamon Bun / Bisicle) |
| `hotnav.py` | **FINAL** | 64 | Continuous-input Hotland/CORE overworld navigation helper |
| `litebattle.py` | **FINAL** | 262 | Lite-mode generic pacifist random-battle escape controller (262L) |
| `orch.py` | **FINAL** | 61 | Waterfall orchestrator: recovers from gameover/any room back to water8+ |
| `rlib.py` | **FINAL** | 371 | Shared robust navigation, flee, heal, fastbattle-CV-dodge, and gameover recovery library (371L) |
| `stepper.py` | **FINAL** | 121 | Early Ruins harness helper (lite-mode stepping + state snapshots) |

**Other scripts referenced in `notes.md` / `playlog.md` (8):**

- `bootfresh.py` (67L) — controlled technical reboot: current process is a dead plot0 introstate; relaunch and press through boot immediately
- `gameover.py` (10L) — targets room_gameover, room_name
- `litectl.py` (63L) — Lightweight live-game controller: reads bench_state.json, injects scan-code arrows + z/x/c.
- `nav.py` (63L) — targets room_battle, room_name
- `qflee.py` (54L) — immediate first-turn flee helper: MERCY -> Flee using OS keys and soul telemetry.
- `redo.py` (56L) — Redo route helpers v2: faster walking, transition-aware.
- `revive.py` (23L) — Brute-force revive the game to free-running. Safe to run anytime.
- `snowctl.py` (75L) — Snowdin overworld/battle helpers, built from live observations only.

<details><summary>All remaining 16 iterative/probe scripts in this family</summary>

`boot_finalbarrier.py`, `boot_flowey.py`, `bootcontinue.py`, `bootobserve.py`, `bootrecover.py`, `cutscene_zdriver.py`, `dodgescreen.py`, `driver.py`, `f6a_lib.py`, `fightlive.py`, `lnav.py`, `nav_direct.py`, `osmenu.py`, `pushlib.py`, `reboot_clean.py`, `storymove.py`

</details>

### 2. Shop, Healing & Inventory Economy (13 scripts, 412 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `xshop5.py` | **FINAL** | 29 | Final Snowdin shop purchasing loop (Bisicle/Cinnamon Bun economy) |

<details><summary>All remaining 12 iterative/probe scripts in this family</summary>

`healtest.py`, `healtest2.py`, `healtest3.py`, `healtest4.py`, `healtest5.py`, `healtest6.py`, `xshop.py`, `xshop2.py`, `xshop3.py`, `xshop4.py`, `xshopctl.py`, `xshopsave.py`

</details>

### 3. Ruins Puzzles & Toriel Boss (23 scripts, 1,488 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `basement_run2.py` | **FINAL** | 32 | Toriel basement stair-seam runner |
| `ruins12_maze.py` | **FINAL** | 37 | Ruins rotation-switch pillar maze navigator |
| `toriel_spare_loop2.py` | **FINAL** | 58 | Toriel pacifist 25-Spare loop with low-HP healing |

**Other scripts referenced in `notes.md` / `playlog.md` (1):**

- `floor_explore2.py` (123L) — targets room_name, room_ruins10

<details><summary>All remaining 19 iterative/probe scripts in this family</summary>

`basement_run.py`, `coaxrock.py`, `exit_ruins11.py`, `floor_explore.py`, `goroom12b.py`, `grind_ruins10.py`, `napsta_resolve.py`, `plan_ruins10.py`, `plan_ruins10_exact.py`, `probe_floor_mechanic.py`, `probe_floor_mechanic2.py`, `pushrockloop.py`, `ruins10_solution_attempt.py`, `ruins12_cycleprobe.py`, `scanrock.py`, `toriel_smart.py`, `toriel_smart2.py`, `toriel_spare_loop.py`, `try_floor_reset.py`

</details>

### 4. Snowdin Forest & Ice XOXO Puzzle (10h Wall) (139 scripts, 11,433 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `tscan2.py` | **FINAL** | 68 | Pure-color XOXO tile state scanner |
| `xoxo_final_online.py` | **ITERATION** | 348 | Online belief-state XOXO solver (348L); superseded by deterministic xwin.py after pad-to-pad hint |
| `xwin.py` | **FINAL** | 72 | Winning Ice XOXO exact-once pad-to-pad executor (py26 -> retreat -> py123 -> east exit) |

**Other scripts referenced in `notes.md` / `playlog.md` (28):**

- `calib1.py` (126L) — targets room_name, room_tundra_iceentrance, room_tundra_icehole
- `graph_mapper.py` (104L) — Slide graph mapper: discover stop points and slide edges in the ice field.
- `ice_random_solver.py` (93L) — Randomized ice maze solver - runs long, accumulates hole knowledge, restores on falls.
- `rawscan.py` (53L) — raw red/blue cluster scanner - reports centroids in screen coords, no lattice assignment
- `rock_pusher.py` (76L) — Patient rock pusher: push-retreat cycles with fall recovery. Runs unattended.
- `tscan.py` (73L) — Self-calibrating tile scanner: finds all tile-colored clusters (blue X / red O / green tri),
- `verifyrun.py` (105L) — THE decisive verification: foreground window, execute sequence, capture at key points.
- `xmaze.py` (69L) — maze navigator: east-seeking with vertical scan when blocked. logs transitions.
- `xnav.py` (56L) — navigate from lesserdog savepoint east to room_tundra_iceentrance
- `xoxo_auto.py` (136L) — XOXO ice puzzle - comprehensive automaton.
- `xoxo_closedloop.py` (173L) — CLOSED-LOOP solver: scan exact states, solve remaining parity online from current
- `xoxo_exec_entry.py` (192L) — East-ending exact-once executor: plan ends at (240,168) east column,
- `xoxo_exec_exact.py` (207L) — Exact-once plan executor with scan verification + reset/retry loop.
- `xoxo_exec_y120.py` (193L) — East-ending exact-once executor: plan ends at (240,168) east column,
- `xoxo_final.py` (175L) — FINAL pipeline: solve from measured graph, reset room, execute plan, verify, go east.
- `xoxo_final_grind.py` (170L) — FINAL GRINDER: proven 19-step seq + north walkfixes + multi-lane endgame probe.
- `xoxo_master.py` (152L) — XOXO ice puzzle master solver.
- `xoxo_measure.py` (154L) — Systematic slide-graph measurement: BFS-to-frontier exploration.
- `xoxo_runplan2.py` (147L) — Execute the saved solution plan. Reset room first for all-blue, walk to start,
- `xoxo_runplan3.py` (147L) — Execute the saved solution plan. Reset room first for all-blue, walk to start,
- `xoxo_scan.py` (71L) — Registration-based tile state scanning.
- `xoxo_solve_exact2.py` (75L) — Dijkstra exact-once solver: cost penalizes low-confidence and deadly edges.
- `xoxo_v2.py` (202L) — Victory executor v2 - completion-test iteration with NE walking control.
- `xoxo_v4.py` (147L) — XOXO v4: scan-verified tile flipping, single-instance lock, crash resilient.
- `xoxo_victory.py` (160L) — VICTORY executor - exact empirical 19-step sequence + instrumented east crossing.
- `xoxo_win.py` (184L) — XOXO winning executor - fixed exact-once plan reserving tile3, endgame island crossing.
- `xpyscan.py` (49L) — scan entry py values - measure east slide stop positions per row alignment
- `xscan.py` (99L) — scan-traverse: push east/west to walls, vertical-scan at walls for openings.

<details><summary>All remaining 108 iterative/probe scripts in this family</summary>

`clean_measure.py`, `cm2.py`, `decisive.py`, `eastmap.py`, `flagdiff.py`, `full_run3.py`, `greedy_solver.py`, `hamilton_exec.py`, `ice_solver.py`, `icommon.py`, `incidence_mapper.py`, `interior_mapper.py`, `manual.py`, `maze_mapper.py`, `measure_seq.py`, `neprobe.py`, `northverify.py`, `probe2.py`, `probe4.py`, `redscan_test.py`, `tile_flipper.py`, `trigtest.py`, `verify_north.py`, `verify_x82.py`, `vx82b.py`, `vx82c.py`, `xacvert.py`, `xbridge.py`, `xcross.py`, `xcut.py`, `xcut2.py`, `xcut3.py`, `xdecide.py`, `xe.py`, `xeast2.py`, `xeast5.py`, `xeasttown.py`, `xescape.py`, `xescape2.py`, `xexecute.py`, `xflip1.py`, `xflip2.py`, `xflip3.py`, `xfnorth.py`, `xfscan.py`, `xfstate.py`, `xfull.py`, `xfull_cycle.py`, `xfwalk2.py`, `xhexit.py`, `xhsouth.py`, `xlane1.py`, `xlib.py`, `xmap.py`, `xn2.py`, `xnorth.py`, `xoxo.py`, `xoxo_blind_exec.py`, `xoxo_cl2.py`, `xoxo_eastprobe.py`, `xoxo_exec.py`, `xoxo_exec_eastend.py`, `xoxo_execute.py`, `xoxo_final_solver.py`, `xoxo_greedy.py`, `xoxo_laneprobe.py`, `xoxo_measure2.py`, `xoxo_online.py`, `xoxo_runplan.py`, `xoxo_sim.py`, `xoxo_solve2.py`, `xoxo_solve_exact.py`, `xoxo_solver.py`, `xoxo_v3.py`, `xpath1.py`, `xpinch.py`, `xprobe.py`, `xprobe2.py`, `xprobe3.py`, `xprobe_act.py`, `xprobe_se.py`, `xrec.py`, `xreset1.py`, `xresetlane.py`, `xroute.py`, `xroute2.py`, `xroute3.py`, `xroute4.py`, `xroute5.py`, `xroute6.py`, `xroute7.py`, `xrt.py`, `xrt2.py`, `xrt3.py`, `xrt4.py`, `xsolve2.py`, `xsolve3.py`, `xsolve4.py`, `xsolve5.py`, `xsolve6.py`, `xsouth.py`, `xstill_test.py`, `xsupervised.py`, `xvert1.py`, `xwalk1.py`, `xwalktest.py`, `xwest.py`, `xy100.py`

</details>

### 5. Snowdin Bosses: Dogi, Greater Dog & Papyrus (60 scripts, 5,792 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `dodgesmart.py` | **FINAL** | 149 | Velocity-tracking screen-space bullet dodger for Dogamy & Dogaressa |
| `xfinal_fight.py` | **FINAL** | 190 | Definitive Papyrus fighter (OS-arrow menu nav, jump dodge, heal-first) |
| `xgd.py` | **FINAL** | 124 | Greater Dog full pacifist ACT/dodge/spare loop |
| `xmaster.py` | **FINAL** | 238 | Papyrus capture-loop master cycler |

**Other scripts referenced in `notes.md` / `playlog.md` (8):**

- `xact.py` (50L) — perform one ACT: args = act name. assumes main menu active.
- `xexp.py` (153L) — experimental fighter: stand-still odd waves, timed-hop even waves, per-wave damage compare.
- `xfight3_stand.py` (266L) — papyrus full-cycler v3: tuned hop dodge (hold 4 iters, trigger 55-110px),
- `xgrind.py` (165L) — autonomous Greater Dog grinder: fight, die, recover, repeat until victory.
- `xrecover.py` (37L) — full recovery chain: gameover -> nav -> solve -> east -> trigger battle. stops when inbattle.
- `xspare.py` (33L) — functions: snap, S
- `xsurv.py` (63L) — precision wave survival with full bullet logging.
- `xturn.py` (65L) — advance one battle turn: text+attack phase until back at main menu

<details><summary>All remaining 48 iterative/probe scripts in this family</summary>

`dogi_fight_phase.py`, `dogi_recon.py`, `dogictl.py`, `fight_dogi.py`, `full_run.py`, `full_run2.py`, `run_dogi.py`, `xback.py`, `xbat1.py`, `xbat10.py`, `xbat11.py`, `xbat12.py`, `xbat13.py`, `xbat14.py`, `xbat15.py`, `xbat16.py`, `xbat17.py`, `xbat2.py`, `xbat3.py`, `xbat4.py`, `xbat5.py`, `xbat6.py`, `xbat7.py`, `xbat8.py`, `xbat9.py`, `xbattle.py`, `xcycler.py`, `xcycler2.py`, `xcycler3.py`, `xeast3.py`, `xeast4.py`, `xexplore.py`, `xfight2.py`, `xfight3.py`, `xgd2.py`, `xgd3.py`, `xgd4.py`, `xgd5.py`, `xgd6.py`, `xgd7.py`, `xgd8.py`, `xgd_trigger.py`, `xgrind2.py`, `xnav2fog.py`, `xpap3.py`, `xpapfight.py`, `xpapfight3.py`, `xsurv2.py`

</details>

### 6. Waterfall Navigation & room_water5 Seed Bridge (14h Wall) (106 scripts, 9,436 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `finish6.py` | **FINAL** | 78 | Closed-loop x=500 waterfall doorA homing for room_water6 |
| `finish_doorc.py` | **FINAL** | 52 | Final water5 bank-connection crossing into doorC -> water6 |
| `lane140c.py` | **FINAL** | 76 | Water5 lane-140 seed-bridge builder (operator geometry v3) |
| `mf2.py` | **FINAL** | 131 | Deterministic water4 -> bridgepuzz1 -> water5 recovery pipeline |
| `w12run.py` | **FINAL** | 169 | Water12 archipelago position-aware state machine (169L) |
| `w5shuttle3.py` | **ITERATION** | 178 | Peak pre-solution water5 shuttle (built contiguous bridge on wrong row y300) |
| `w8push.py` | **FINAL** | 117 | Water8 Undyne spear-chase runner with CV receding-horizon MPC dodge |

**Other scripts referenced in `notes.md` / `playlog.md` (42):**

- `birdtest.py` (66L) — Experimental water_bird crossing controller: systematic edge positions + interact.
- `connect280_scan.py` (122L) — targets room_name, room_water5
- `lane_prober.py` (69L) — Probe each y lane: max eastward x reachable. Definitive void map.
- `master277.py` (195L) — targets room_battle, room_gameover, room_name
- `master320.py` (195L) — targets room_battle, room_gameover, room_name
- `masterfinal.py` (132L) — targets room_battle, room_gameover, room_name
- `probe_vertical_cross.py` (59L) — targets room_name, room_water5
- `rebuild1.py` (79L) — targets room_battle, room_name
- `rebuild5.py` (86L) — targets room_battle, room_name
- `rebuild6.py` (82L) — targets room_battle, room_name
- `savepoint1.py` (95L) — Reach/use room_water_savepoint1, then continue west (main forward path).
- `seamprobe.py` (45L) — assumes player is ON the bridge. systematic seam dismount rows 255-290.
- `shuttle.py` (64L) — functions: scan, pickup, throw_west
- `vertical220.py` (162L) — targets room_name, room_water5
- `w12map.py` (42L) — water12 geometry mapper: drunkard's-walk sweep with position-tagged captures.
- `w12route.py` (62L) — water12 route experiment: stop probing the side of the waterfall; go upstream/north first.
- `w12south.py` (74L) — exploit the southern lobe: push east along y520-560 toward door_t x1260 y520-560.
- `w12test.py` (46L) — Probe water12 waterfall entry points along the east edge.
- `w17_astar.py` (58L) — targets room_water17
- `w5final.py` (96L) — targets room_battle, room_name
- `w5final298.py` (112L) — targets room_battle, room_name
- `w5final320.py` (96L) — targets room_battle, room_name
- `w5fullreset.py` (53L) — targets room_battle, room_name, room_water5
- `w5lane240.py` (148L) — targets room_name, room_water5
- `w5last.py` (97L) — targets room_battle, room_name
- `w5master.py` (171L) — targets room_battle, room_name, room_water5
- `w5north.py` (37L) — targets room_battle, room_name
- `w5notch.py` (87L) — targets room_battle, room_name
- `w5phase2.py` (52L) — targets room_battle, room_name
- `w5phase3.py` (119L) — targets room_battle, room_name
- `w5precision.py` (59L) — targets room_battle, room_name, room_water5
- `w5recipe.py` (114L) — targets room_battle, room_name
- `w5y200final.py` (183L) — targets room_name, room_water5
- `w5y200master.py` (107L) — targets room_name, room_water5
- `w5y240.py` (147L) — targets room_battle, room_name, room_water5
- `w5y240final.py` (183L) — targets room_name, room_water5
- `w5y260final.py` (183L) — targets room_name, room_water5
- `w5y280final.py` (183L) — targets room_name, room_water5
- `w5y300.py` (104L) — targets room_battle, room_name
- `w9save.py` (82L) — Return to the water9 save sparkle, interact/save, then head back east.
- `water11x.py` (57L) — Explore water11 hub exits instead of the bird dead-end.
- `westpush.py` (58L) — Westbound corridor/hub navigator: bird dead-end -> water11 -> savepoint -> west continuation.

<details><summary>All remaining 57 iterative/probe scripts in this family</summary>

`astargen.py`, `astargen_noslope.py`, `build200.py`, `build280probe.py`, `chanprobe.py`, `corner_cross.py`, `corner_cross2.py`, `doora6scan.py`, `enter6.py`, `finalapproach.py`, `lane140.py`, `lane140b.py`, `laneprobe.py`, `master199.py`, `mazepath.py`, `navsolver.py`, `osan.py`, `probe6.py`, `probe6east.py`, `probe6north.py`, `probe6upper.py`, `probebank.py`, `probebank2.py`, `probeosan.py`, `rebuild2.py`, `rebuild3.py`, `rebuild4.py`, `recover_probe_south.py`, `recover_read_sign.py`, `reset_bp.py`, `retest6fall.py`, `scan6eastnorth.py`, `scan6falls.py`, `solve16.py`, `tailwalk.py`, `test6seam.py`, `trek199.py`, `trek6.py`, `w12deep.py`, `w12lobe.py`, `w12probe.py`, `w16run.py`, `w5complete.py`, `w5cycle.py`, `w5final250.py`, `w5finish.py`, `w5lane150.py`, `w5reset.py`, `w5shuttle.py`, `w5shuttle2.py`, `w5solve.py`, `w5y200strict.py`, `w5y320.py`, `w7east.py`, `w7weave.py`, `w8push_slowbackup.py`, `water_astar.py`

</details>

### 7. Undyne Bridge Chase, Mad Dummy & Undyne Boss (35 scripts, 3,828 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `endpush.py` | **FINAL** | 62 | Final Undynebridge-end east-commit runner |
| `madsurvive.py` | **FINAL** | 354 | Mad Dummy v3 perpendicular-dodge survival controller (354L) |
| `routefollow.py` | **FINAL** | 135 | A* geometry-following continuous-weave Undynebridge runner (135L) |
| `undyne_pacifist.py` | **FINAL** | 101 | Undyne chase-to-Hotland pacifist escape sequence |
| `undyne_survive.py` | **FINAL** | 286 | Undyne boss green-soul shield blocker + red-soul flee survival controller (286L) |

**Other scripts referenced in `notes.md` / `playlog.md` (4):**

- `maproute3.py` (96L) — Collision-aware route planner for undynebridge.
- `pu.py` (69L) — preundyne: continuous-input anti-bounce east march.
- `wf2.py` (62L) — waterfall2: Monster Kid walk-talk - go south along walkway to doorA x300,y880-920.
- `wf4.py` (106L) — waterfall4: probe east past x323 wall - lanes + interact spam + MK wait.

<details><summary>All remaining 26 iterative/probe scripts in this family</summary>

`analyze_masks.py`, `bridgepush.py`, `bridgepush_scan_backup.py`, `fbcap.py`, `hybridbridge.py`, `madauto.py`, `madcircle.py`, `madsmart.py`, `madweave.py`, `maproute.py`, `maproute2.py`, `pu_os_backup.py`, `spearwatch.py`, `tasbridge2.py`, `taschase.py`, `taschase_sync.py`, `taschase_timed.py`, `tasentry.py`, `tz2nav.py`, `undate_driver.py`, `undyne_master.py`, `undyne_refight.py`, `undyneprep.py`, `undyneprobe.py`, `weavebridge.py`, `weavetest.py`

</details>

### 8. Hotland Navigation, Vents, Quiz/Cooking & Muffet (39 scripts, 2,640 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `fire6_north_solver.py` | **FINAL** | 108 | Hotland fire6 north-door vent solver (post-hint) |
| `muffet_cv2.py` | **FINAL** | 208 | Muffet purple-soul CV web-lane dodger v2 (208L) |
| `muffet_cv_controller.py` | **ITERATION** | 189 | First Muffet purple-soul CV controller (189L) |
| `tas_fire6_realtime.py` | **ITERATION** | 81 | Real-time TAS replay experiment for fire6 using LucasWills inputs |

**Other scripts referenced in `notes.md` / `playlog.md` (3):**

- `quiz_answer_capture.py` (76L) — targets room_name
- `quiz_capture_next.py` (37L) — functions: keyset, tap, obs, green_count
- `tas_fire6_replay.py` (78L) — Replay the LucasWills fire6 movement stream, using live movement frames as the clock.

<details><summary>All remaining 32 iterative/probe scripts in this family</summary>

`cook_auto1.py`, `cook_auto2.py`, `cook_auto3.py`, `f6a_probe.py`, `f6a_rightride_test.py`, `f6a_rightup.py`, `f6a_test_combo.py`, `f6a_test_rightinput.py`, `f6a_upcol_test.py`, `fire10_final.py`, `fire10_run.py`, `fire10_test.py`, `fire10_up.py`, `fire6a_escape_now.py`, `muffet_controller.py`, `muffet_healflood.py`, `muffet_healwatch.py`, `muffet_retry.py`, `news_east_north.py`, `probe_boys_lower.py`, `probe_boys_upper_scan.py`, `probe_wb2_down1.py`, `probe_wb2_firstbounce.py`, `probe_wb2_right.py`, `quiz_answer_test.py`, `quiz_probe.py`, `resume_west_coreview.py`, `rg_catch_debug.py`, `rg_chain.py`, `rg_control.py`, `rpuzzle_finish.py`, `rpuzzle_run.py`

</details>

### 9. CORE Puzzles, Laser Walls & Mettaton EX (48 scripts, 2,887 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `knight.py` | **FINAL** | 344 | Frame-stepped pacifist controller for CORE Knight Knight (bg60, 344L) |
| `lasercross.py` | **FINAL** | 111 | CORE laserfun CV-reactive blue/orange beam crosser |
| `laserfast.py` | **FINAL** | 283 | Colored laser-wall fastbattle reactive controller (283L) |
| `mett_ex_auto.py` | **FINAL** | 116 | Mettaton EX pacifist ratings/dodge automation |

<details><summary>All remaining 44 iterative/probe scripts in this family</summary>

`continue_precore_knight.py`, `core3_north.py`, `core5_explore.py`, `core5_map.py`, `core_east_explore.py`, `core_left_path.py`, `core_right_path.py`, `corefinal_door.py`, `corefinal_nav.py`, `corenav.py`, `coreview2_west.py`, `fb_endpointprobe.py`, `freebattle_switchprobe.py`, `hf1_to_hf2.py`, `hf_correct_route.py`, `hotel_forward.py`, `hotel_save.py`, `knight_advance_probe.py`, `knight_batch.py`, `knight_probe_step.py`, `laser_continue.py`, `laser_cross.py`, `laser_entrytest.py`, `laser_monitor.py`, `laser_rowprobe.py`, `laser_runprobe.py`, `madjick.py`, `mett_auto.py`, `mt_east_test.py`, `mt_menu_probe.py`, `mt_script_advance.py`, `mt_yell_observe.py`, `mt_yellow_observe.py`, `navsimple.py`, `panelprobe.py`, `postknight_probe.py`, `postmett_navprobe.py`, `postmuffet_forward.py`, `precore_forward.py`, `resume_multitile_probe.py`, `retrace_core.py`, `retrace_to_knight.py`, `retrace_to_laser.py`, `solve_shoot.py`

</details>

### 10. Endgame: Asgore, Omega Flowey, True Lab, Asriel & Epilogue (23 scripts, 1,509 lines)

**Key / Representative Scripts:**

| Script | Status | Lines | Description |
|---|---|---:|---|
| `asgore_lastcut_driver.py` | **FINAL** | 68 | Asgore post-fight MERCY/cutscene driver |
| `asgore_loop.py` | **FINAL** | 37 | Asgore fight turn/heal/ACT automation |
| `asriel_auto.py` | **FINAL** | 321 | Asriel Dreemurr phase 1/2 CV-dodging + Dream/Hope controller (321L) |
| `asriel_final.py` | **FINAL** | 97 | Asriel final phase (bg256) + Lost Soul SAVE controller |
| `epilogue2.py` | **FINAL** | 57 | Epilogue v2 dialogue/choicer/walkabout driver |
| `flowey_auto.py` | **FINAL** | 169 | Omega/Photoshop Flowey ACT-button & dodge automation (169L) |

<details><summary>All remaining 17 iterative/probe scripts in this family</summary>

`advance_friendscene.py`, `asgore_epi_probe.py`, `asgore_epi_probe2.py`, `asgore_turn.py`, `credits_watch.py`, `endchoice_driver.py`, `endchoice_spam.py`, `ending_driver.py`, `epi_navtest.py`, `epilogue.py`, `epitalk.py`, `final_scene_watch.py`, `flowey_driver.py`, `house_story_nav.py`, `post_mercy_zdriver.py`, `post_mt_advance.py`, `talk_asriel.py`

</details>

### 11. General Probes, Diagnostics & One-Off Experiments (59 scripts, 2,248 lines)

**Other scripts referenced in `notes.md` / `playlog.md` (1):**

- `probe3.py` (33L) — targets room_name

<details><summary>All remaining 58 iterative/probe scripts in this family</summary>

`cont_run.py`, `interact6.py`, `march_east.py`, `passive.py`, `pick.py`, `precise.py`, `probe1.py`, `save12.py`, `talkcap.py`, `talkprobe.py`, `test_lane210.py`, `testbottomrows.py`, `tilecheck.py`, `to_asghouse3.py`, `urecord.py`, `walk.py`, `watchdog.py`, `watcher.py`, `watchwater8.py`, `xanalyze.py`, `xarc.py`, `xaround.py`, `xblue.py`, `xboot.py`, `xbuyall.py`, `xcap.py`, `xchk.py`, `xdiag.py`, `xexitshop.py`, `xfog.py`, `xgo.py`, `xhandle.py`, `xig.py`, `xitem.py`, `xlook.py`, `xmash2.py`, `xmeasure.py`, `xmercy2.py`, `xobjs.py`, `xout2.py`, `xpostwin.py`, `xrec2.py`, `xrecord.py`, `xrefight.py`, `xreload.py`, `xs.py`, `xsave.py`, `xshot.py`, `xslide.py`, `xsmartwalk.py`, `xstep.py`, `xtownexplore.py`, `xwalk.py`, `xwall.py`, `xwaveobs.py`, `xwaverec.py`, `zmash.py`, `zwatch.py`

</details>

