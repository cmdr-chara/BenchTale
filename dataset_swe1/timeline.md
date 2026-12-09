# SWE-2.1 Run Timeline Alignment (`playlog.md` <-> Wall-Clock <-> Game State)

Machine-readable table: [`timeline.csv`](timeline.csv) (43 segments spanning all 1,546 lines of `playlog.md`).

All timestamps are in **UTC** (the VM system clock used by Devin CLI exports, `git`, and `watchlog.txt`).

## Evidence Sources & Confidence Levels

Each row in `timeline.csv` is tagged with a confidence tier:

- **`exact`** — Exact ISO-8601 UTC timestamps of `playlog.md` write tool calls extracted directly from the ATIF v1.7 session exports in `exports/`.
- **`anchored`** — Pinned to minute-level ground truth from one or more of:
  - `dataset_v1/watchlog.txt` & `dataset_v1/progression_timeline.json` (Snowdin/Waterfall window: 2026-12-06 04:06 -> 2026-12-07 15:01, 272 state transitions).
  - `leaderboard/swe-2-1_agentic_devincli_ruinscomplete_2026-12-05.json` (`wall_clock_min: 841`) + git commit `805b3a5` (`2026-12-05 13:14:51Z`).
  - `notes.md` explicit timestamps (`01:20`..`07:25` on Dec 8, Unix epochs `17967364xx`/`1796737599` = Dec 8 `13:26`..`13:46Z`, `Dec 9 ~13:50`).
  - `playlog.md` internal timestamps (`07:47` cutoff) and `hints/resume_truepacifist_playlog.txt` ("4+ hours").
  - `saves/file0_*` in-game save timers (frames at 30 fps, line 549 of Undertale `file0`).
- **`interpolated`** — Ordered strictly between adjacent `exact`/`anchored` points; approximate wall-clock time within the enclosing interval.

## High-Precision Anchors (Direct Evidence)

### 1. ATIF Export Windows (`exports/`)

| Export file | Session ID | Start (UTC) | End (UTC) | Steps | `playlog.md` lines written (exact UTC) | Game region / plot |
|---|---|---|---:|---:|---|---|
| `export46.md` | `chill-sound` | 2026-12-07 20:43:58 | 2026-12-07 21:40:33 | 98 | L483–491 at `21:39:09` | `room_water5` -> `room_water6` (plot 106->107) |
| `export48.md` | `lyrical-algebra` | 2026-12-08 00:32:10 | 2026-12-08 00:40:12 | 29 | *(boot/workspace check)* | `room_introstory` / water5 state check |
| `export51.md` | `false-health` | 2026-12-08 08:18:56 | 2026-12-08 09:29:22 | 79 | *(notes.md write at `09:28:41`)* | `room_water_undynebridge` (plot 113) |
| `export53.md` | `classy-crow` | 2026-12-08 11:13:27 | 2026-12-08 13:10:44 | 157 | *(inline s21 log at `12:36:30`)* | `room_water_undynefinal` (plot 121->122) |
| `export57.md` | `honored-fragment` | 2026-12-08 17:27:34 | 2026-12-08 20:38:34 | 129 | *(notes.md rpuzzle at `20:06:15`)* | Hotland cooking -> `room_fire_rpuzzle` (plot 135->140) |
| `export59.md` | `purrfect-paint` | 2026-12-08 23:33:26 | 2026-12-09 02:18:43 | 148 | L699–726 at `01:51:09`, `02:09:45` | `walkandbranch2` -> `shootguy_4` -> Muffet (plot 164->165) |
| `devin-teal-castanet.json` | `teal-castanet` | 2026-12-09 11:57:22 | 2026-12-09 14:48:36 | 144 | L1133–1152 at `14:25:22`, `14:38:42`, `14:45:12`, `14:48:12` | Epilogue Waterfall -> River Person -> Snowdin (plot 999) |
| `devin-animated-flea.json` | `animated-flea` | 2026-12-09 19:14:21 | 2026-12-09 19:38:59 | 92 | L1489–1546 at `19:30:43`, `19:32:06`, `19:32:55`, `19:34:05`, `19:36:01`, `19:37:07`, `19:38:19` | Barrier crossing -> Surface -> Credits -> THE END (plot 999) |

### 2. Save-File In-Game Playtime Anchors (`saves/file0_*`)

Undertale `file0` stores cumulative active gameplay frames (at 30 fps) on line 549. These measure in-game time (excluding deaths, reloads, and CLI thinking pauses):

| Save file | Plot | Room ID | Gold | Kills | In-game timer | Approx. wall-clock |
|---|---:|---:|---:|---:|---:|---|
| `file0_spidersave_backup` | 164 | 176 | 19 | 0 | 29.36 h (105,704 s) | 2026-12-09 ~01:45Z |
| `file0_premett_backup` | 185 | 210 | 149 | 0 | 30.03 h (108,104 s) | 2026-12-09 ~06:30Z |
| `file0_castle_elevator_plot199_backup` | 199 | 216 | 149 | 0 | 30.38 h (109,375 s) | 2026-12-09 ~07:45Z |
| `file0_sanscorridor_plot199` | 199 | 231 | 149 | 0 | 31.17 h (112,214 s) | 2026-12-09 ~08:30Z |
| `file0_postneutral_backup` | 208 | 236 | 149 | 0 | 31.52 h (113,468 s) | 2026-12-09 ~09:30Z |
| `file0_postundyne_backup` | 208 | 139 | 149 | 0 | 32.20 h (115,928 s) | 2026-12-09 ~10:30Z |
| `file0_theend_postasriel_backup` | 999 | 236 | 149 | 0 | 34.46 h (124,060 s) | 2026-12-09 ~12:15Z |

## Major Run Phases Overview

| Phase | Wall-Clock (UTC) | Duration | `playlog.md` lines | Plot range | Major Walls / Notes |
|---|---|---:|---:|---:|---|
| **1. Ruins** | Dec 4 22:50 -> Dec 5 12:51 | ~14.0 h | L1–135 | 0 -> 30 | Toriel basement stairs (~2h, 1 hint); Toriel spared on 3rd try (2 deaths) |
| **2. Snowdin** | Dec 5 12:51 -> Dec 7 01:15 | ~36.4 h | L136–335 | 30 -> 101 | Big XOXO tree switch; Ice XOXO (~10h, 5 hints); Greater Dog; Papyrus capture-skip |
| **3. Waterfall** | Dec 7 01:15 -> Dec 8 13:46 | ~36.5 h | L336–501 | 101 -> 122 | `room_water5` seed bridge (~14h, 11 hints incl. operator misdirects); `water8` & `undynebridge` chases; Undyne boss |
| **4. Hotland & CORE** | Dec 8 13:46 -> Dec 9 07:47 | ~18.0 h | L502–780 | 122 -> 199 | `fire6` north door hint; `walkandbranch2`; Muffet (purple-soul CV); CORE battles; Mettaton EX |
| **5. Endgame & True Lab** *(retrospective gap)* | Dec 9 07:47 -> Dec 9 11:57 | ~4.2 h | L781–826 | 199 -> 999 | **Playlog silent for ~4h**; reconstructed retrospectively after operator intervention (`resume_truepacifist_playlog.txt`) |
| **6. Epilogue Walkabout & Asriel** | Dec 9 11:57 -> Dec 9 19:14 | ~7.3 h | L827–1460 | 999 | Densest prose (634 lines); full Underground backtrack to Ruins flower bed |
| **7. Barrier, Surface & Credits** | Dec 9 19:14 -> Dec 9 19:39 | ~0.4 h | L1461–1546 | 999 | Reloaded barrier save; Surface sunset; Special Thanks dodge; THE END |

## Alignment Notes for Downstream ML

1. **Non-linear playlog entry at L781–826**: Lines 781–826 were written around `2026-12-09 12:00Z` but describe events from `07:47Z–11:57Z` (Asgore, Omega Flowey, Neutral ending, Undyne/Alphys dates, True Lab, Asriel). Do **not** align L781–826 to frames taken at `12:00Z` — pair them with the `07:47Z–11:57Z` window or mark as retrospective summaries.
2. **Sparse playlog during boss grinds**: Lines 492–501 compress ~16 hours of Waterfall (`water6`..Undyne boss) into 10 lines while the agent focused on writing controllers and logging into `notes.md`. For fine-grained alignment in that window, use `notes.md` (lines 113–323) and `exports/export51.md` + `export53.md`.
3. **TAS alignment (`tas_data/`)**: `tas_data/dataset/labels.csv` covers the same True Pacifist plot spine (0 -> 999) in 144,129 frames (1:20:04). Cross-dataset alignment between `dataset_swe1` and `tas_data` should join on `(room, plot)` milestones rather than wall-clock time, because SWE-2.1 spent ~87x longer in wall time (~116h vs 1.33h) due to stalls, retries, and narration.
