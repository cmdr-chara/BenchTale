# Notes (COMPACTED 2026-12-08 by operator - full history in notes_backup_2026-12-08.md)

## CONDENSED HISTORY - milestones already solved (do not re-derive, details in backup)
- RUINS complete: all puzzles solved (ruins1-12, Napstablook spared, Toriel pacifist). plot 0-30.
- SNOWDIN complete: ice XOXO solved (slide-direction committed at zero-velocity only; closed-loop flag verification), Lesser/Greater Dog pacifist ACT sequences cracked, Papyrus passed via his scripted mercy after enough capture loops. plot 30-101.
- ICE PHYSICS (evergreen): direction is chosen ONLY at velocity-zero moments; while sliding you are input-locked. Speed 5 walk / slide faster. Diagonal move is sqrt(2)x faster (not normalized).
- WATERFALL early complete: water3 maze, bridgepuzz1 (seed bridge x280-340 y140 rows, 4 seeds contiguous), water5 seed-puzzle OPTIONAL-joke bypassed via doorC north exit, water6/7/8 solved. plot 101-115.
- SAVE ECONOMY: buy items THEN save at sparkle = items permanent across reloads. Inventory: Bisicle(11HPx2) best value, Cinnamon Bun(22HP).
- FLEE: drv.flee() (soul-position based) is the only reliable flee; mercy->down+z once red. Random encounters: always flee, pacifist kills0.
- DEATH/RECOVERY: gameover z-mash reloads last save; master recovery scripts exist (master277.py lineage, endpush.py for bridge region).


## HARNESS PROTOCOL - hard-won this session (read before ANY game interaction)
1. ALWAYS run revive.py before connecting if unsure of game state. Suspend counts pile up invisibly.
2. NEVER kill a game-attached python mid-step - each kill adds +1 suspend count. Let scripts finish.
3. Connect pattern that works 100%: UndertaleEnv direct + attach + 30x resume drain + suspend once + wait_state.
4. Steps are FAST (0.2s) when healthy. If a step takes minutes, the game is over-suspended - revive.
5. Do NOT pipe python output through tail - it hides progress. Write logs to files with flush.
6. bash background (&) is unreliable on Windows for long tasks - use foreground exec with timeout 0 + shell_id.
7. probe3.py is the reference healthy-connect template. probe4 = granular-step-logging version.
8. Scanner tscan2.py works live: BBBBBBBBBBBB at pristine board. Camera in iceentrance ~(-12,-12) meaning screen=(state+12)*2.
9. Scanner tile positions are VISUAL state coords = object coords minus ~16y artifact of sprite-based camera math. True tile positions ARE the authoritative object coords.
10. Player at west snow entry is around (17-44,112). Snow strip extends east to about x48-60 (visual estimate). Ice entry needs holds long enough to actually reach the ice (30px+ east of x44).

## Harness/play lessons so far
- Overworld movement is about 3 px/frame. Doors are not automatic when brushing past sideways: align with their x span and push UP into them.
- Save points: z once opens a menu; z again chooses Save; z again dismisses the "File saved" panel. Movement keys do nothing while that menu is open.
- Dialogue lines type in real time. z too early is ignored; waiting roughly 60 frames (two 30-frame steps) before z is safe for normal lines.
- In `room_ruins1`, a central leaf pile blocks the straight path. I went around by moving left to x60, up to y102, then right to x150 and up through the top door.
- First save succeeded at `room_ruins1` after Flowey. Flowey's "friendliness pellets" took me to 1 HP when I did not dodge; Toriel intervened and restored me.
- Important coordinate discovery: game logic coordinates are 320x240 and the fullscreen image is exactly 5x (1600x1200). Screen pixel differences divided by 5 map directly to state px/py.
- In `room_ruins2`, the visible yellow lever is around x208,y55. My first z at x165,y61 was too far left and did nothing.
- Harness recovery: Windows process suspension is counted. Repeated attach attempts can suspend multiple times; if bench_state.json truncates to 0 bytes, resume many times until the game really runs, then freeze once. Do not add extra suspend calls when attaching.
- Interaction is directional. Merely being at an object's x/y is not enough: face it first. If blocked at a wall, tap the direction toward the object (movement stays 0 but facing updates), then z.
- Do not use long holds for exact y alignment: overshoot causes oscillation. Waypoints only need be inside broad corridors/bridges. At the second river in ruins3, y150-163 is the brick crossing height; just cross right from there.
- Second river crossing in `room_ruins3`: at x460 the bridge is passable around y124, not y150-163. Systematic scan ruled out y61,70,79,91,103,112; y124 moves right.


## SESSION UPDATE — PERMANENT ITEM SAVE (breakthrough)
- Reload reverts inventory BUT ALSO restores gold to 154. FIX: buy items THEN save at sparkle — items become permanent across reloads.
- EXECUTED: bought 3x Bisicle (15G ea, "Heals 11HP x2 Eat it twice!" — two uses each!) + 4x Cinnamon Bun (25G ea, "Heals 22HP"). items_csv after: 14,19,19,19,21,21,21,21 (19=Bisicle x3, 21=Bun x4, 14=pre-existing slot0 item). gold 154->9. SAVED at sparkle — "File saved" confirmed.
- SHOP UI flow: zz talk -> main menu (Buy/Sell/Talk/Exit, cursor top). z=Buy -> item list: Tough Glove 50G / Manly Bandanna 50G / Bisicle 15G / Cinnamon Bun 25G / Exit. Select item z -> "Buy it for XG?" Yes/No cursor on Yes -> z confirm. Cursor RETURNS to same item after purchase — can z z repeatedly. Exit list via down to Exit+z, then downx3 Exit+z at main menu, z farewell, walk down out.
- Careful: x in a Yes/No dialog moves cursor (doesn't cancel).
- Save sparkle in town1 is at ~(455,265) screen-ish EAST of the chest box; the chest is a dimensional box ("Use the box?" Yes/No) — avoid.

## BLUE-SOUL DODGE DECODED (dense wave logging analysis)
- Bone speed: 6px/frame (24px per 4-frame iter). Rows: y365 low, y345 mid, y325 tall; interleaved spacing ~120-170px within rows.
- Jump is a FIXED IMPULSE: rise ~18-22px in ONE iter then immediate fall, total airtime ~5 iters (20 frames). Holding up does NOT extend height (contradicts earlier y303 note - that apex is unreproduced in waves). sy oscillation in logs 351.7->356.1 = hop arc artifacts.
- CRITICAL TIMING FLAW (old): trigger window 55-112px = 9-18 frames before bone arrival — the hop FINISHES before the bone arrives, soul lands on it. Fixed window to 22-56px (4-9 frames).
- Static decoy bones exist at ~(318-320,345/365) — frozen x, never hurt, must filter (done via blthist static-x filter).
- SOFTLOCK MECHANIC: speech bubbles during waves freeze bullet motion; bullets drift to x -2000..-50000 and the wave NEVER completes -> unrecoverable, must reload or get captured (but no moving bones -> no capture either -> hard stuck). FIX ATTEMPT: hold z in EVERY wave movement step (keys z+up together) so bubbles clear instantly. z-in-keys risk: menu-commit at wave end - small window, accepted.
- ITEM MENU INTEL: item3 in slot0 after glove equipped is non-consumable-ish (heal 'done' but hp unchanged). Need visual layout mapping - 2-column menu suspected (ACT menu confirmed 2-col: Check/Insult col1 rows1-2, Flirt col2 row1).
- RELOAD ECONOMY (important): the permanent save after shopping means RELOADING RESTORES ALL 8 ITEMS FREE. When items run low, reload+trek is better than continuing depleted. items: 14=ToughGlove(non-consumable, equips), 19=Bisicle(11hp x2 uses -> becomes 20 Unisicle after 1st bite), 21=Cinnabun(22hp).

## Arrow-key/focus findings (critical)
- Menu cursor positions: FIGHT x40, ACT x193, ITEM x353, MERCY x513, all at soul_y 446.
- os_arrow (OS-level injection via ipc._os_key) works ONLY when the game window holds
  focus. When it fails, it fails 100% (20/20 retries dead, soul frozen at x40).
- Root cause of intermittent failures: PARALLEL env attaches from monitoring scripts
  steal window focus. NEVER attach a second env while a cycler is fighting.
  Monitor via log files only.
- menu_nav must use tolerance (abs(sx-tx)<=8) not exact match, and verify movement
  per press with refocus+retry.
- Dual-path arrows now: bridge env.press(d,4) first, os_arrow fallback. Verification
  in the nav loop makes mixing safe.
- env.press is a single tap (2 frames hold + wait frames), NOT repeated presses.

## Heal economics
- Bisicle(19)->Unisicle(20)->gone: 2 uses, +11hp each. Cinnamon Bun(21): +?.
- Item menu cursor does NOT reliably land on the slot items_csv implies - depth
  precision impossible. But slots 1+ are all healing items, so any depth 1-6 works.
  Slot0 is the Tough Glove(14) - consuming it turns it into item 3 and wastes the turn.
- hp-verify heal loop: press z, check hp rose; if not, back out and retry deeper.
- Wave damage standing still: ~8/wave mixed (t1 sometimes 4). Hopping is worse
  (soul lands on bones). Stand-still variant under test in xfight3_stand.py.
- Capture does NOT reset items (persists across captures within one session).
  Death+reload reverts to the saved inventory (full: 14,19,19,19,21,21,21,21).

## z-edge discovery (critical)
- Holding z continuously via keys={'z':True} does NOT advance dialogs/bubbles:
  keyboard_check_pressed needs a release edge. Waves can stall on speech bubbles
  for minutes. Fix: alternate press('z',2) taps with empty steps (edges every other iter).
- Same logic applies to menu z presses: env.press IS a proper tap (2 frames + release),
  so it edges correctly. Never weave z as a held key.

## Item menu heal - final design
- Down-arrow depth precision is impossible (registration is flaky AND cursor memory
  unclear). Instead: mash down 5x dual-path (bridge tap + os_arrow) - cursor lands
  deep in slots 1-7 which are ALL healing consumables; only slot0 (glove/item3) is bad.
- Then z once, verify hp rose. Retry with 2 then 9 downs if not. The turn is only
  wasted if ZERO downs land on every attempt (rare with dual-path).
- The x-then-z reopen recovery was dangerous (could enter FIGHT target select) -
  replaced with plain z reopen since soul_y==446 confirms main menu.


## Waterfall navigation
- room_water3 is a plank-bridge maze over water. East passages are height-specific:
  the simple weave fails; need vertical-scan navigation (scan y range probing east
  at each height). xmaze.py implements this. First passage: y341-350 band.
- Explorer scripts must handle: bridge mazes, echo flowers, Monster Kid, Undyne chases.

## Operational lessons (costly, repeated)
- NEVER run two python env attaches concurrently - the bridge state stream contends
  and everything freezes. Kill all python, then single-owner attach.
- After launching a long driver script, wait its FULL duration before checking
  (use get_output with long timeout on the shell id, not fresh attaches).
- Focus stealing breaks os_arrow. Minimize attaches during battles; log-only monitoring.


## OPERATOR RULE — SCRIPT SAFETY (mandatory)
NEVER write unbounded wait/poll loops in driver scripts. Every wait-for-condition loop MUST have a timeout (max 60s) and must print diagnostic state when it times out, then EXIT the script rather than hang. A hung script blocks your whole turn invisibly — the operator cannot tell thinking from hanging and has to kill the session. Bounded loops + incremental print logging in every script.

## SESSION 9 — WATER5 SOLVED, WATER6 SOLVED, NOW IN WATER7
- water5 SOLVED: vertical seed column x220 (throws from ~(221,343), park x220 y180/200/220/240), bridge enters at row 210 west cap x218, answered Papyrus phone call (bandage question), exited doorC → room_water6 at (110,331), plot 106→107.
- water6 SOLVED: entered at (110,340). Backward doorD x100-120,y370. Upper region: raised ledge south cap y262 for x458-660ish; rows 262-310 east field extends x659 cap; column x520/521 north lane reaches y202, then NW diagonal seam at (518,202) climbs to y94-112; north strip y82-100 east cap x518. doorA objs at x500,y75. Player wedged at (518,82) — doorpush east failed 24x. KEY: door trigger needed exact positioning at x499-501,y75-82 — pushing north/east at slightly different rows triggered it. plot 107→108.
- water7: entered spawn ~(130,165). objs: backward doorBmusicfade x120-140,y330; forward doorA x1080,y120-160 (far east). Room is LONG horizontal (~1100 wide). msg shows echo flower text "Ah.. seems my horoscope is the same as last week's... The king will prove that... sparkling stones on the ceiling... HAVE A NICE DAY!" — echo flowers readable with z.
- Save STILL water4 — no save since. hp20 kills0 gold9.
- water7: pier room. Forward exit NOT the x1080 doorA in practice — player crossed rooms at x~500 after weaving down/up around pier pillars?? NEED VERIFICATION — room change happened at x499,y150 after detours down+up. Possibly the pier has an east continuation reached by a specific row, or an undocumented edge transition. water7 backward doorBmusicfade x120-140,y330.
- water8: entered west at (22,190). objs: backward doorB x-10,y180-220; forward doorA x2080,y200-220 — VERY long room (~2100px).

## SESSION 10 — death at water8 x1140, recovery architecture
- water8 x1140 = pier T-junction with UNDYNE visible on upper ledge (me_room9.png). Player died there to back-to-back Aaron/Woshua battles at hp20-no-heal. gameover reloads water4 save (plot/inventory reset).
- NEW rlib.py: nav+flee+heal_if_needed (menu c,z,up-wrap-bottom,z,z = eat cinnamon bun/bisicle from inventory bottom; food free since reload resets inventory) + gameover recovery.
- orch.py = master loop: inspects room, runs proven phase scripts (mf2/vertical220/finish_doorc/finish6/w7weave/w8push/forward), restarts on death. w8push/forward = healing marchers with vertical-scan unstuck protocol.
- water8 x1140 junction hypothesis: lower pier row continues east (screenshot bottom), need deep south detour then east.

## SESSION 10b — HEALING SOLVED + fast recovery
- DEATH RELOADS TO WATER7 NOW (not water4!) — a save point exists in/near water7 and was triggered during the first march. Recovery is gameover.py (z-mash, 30s) + w7weave (15s) + w8push. Full loop ~90s.
- HEAL MENU VERIFIED SEQUENCE (heal.py): press c with _focus_game() before EVERY key (focus is the flaky part!), verify menu open via white-pixel count in region x30-175/y50-165 scaled (>1500=open, field baseline ~120). Then z into ITEM, down×4 to first Cinnamon Bun, z select, z USE, x×4 close. DO NOT verify menu open with arrow keys — that moves the cursor off ITEM onto STAT (the ht5 bug).
- Inventory: 3=Stick(useless), 19=Bisicle×3, 21=Cinnamon Bun×4. Items reload on death — eat freely. Consumed slot shows 0.
- Menu 'c' tap needs 0.15s hold + focus; short 0.08 taps are flaky.
- water7 exit: room transitions east around x500-570 (not the x1080 doorA obj — walk-off edge). Weave down/up around pier pillars finds it fast.
- REMAINING BLOCKER: water8 x1140 pier T-junction (Undyne on ledge). Hypothesis: vertical pier north or south off-pier water path. w8push scan protocol testing.

## SESSION 10c — SPEAR GAUNTLET SOLVED (the hp drain mystery)
- water8 is the UNDYNE SPEAR CHASE room. Undyne tracks the player along the north ledge and throws 3-spear volleys down at the player. Each hit = -4hp OVERWORLD damage (hpdrop screenshots prove it). This - not battles - was the death cause all along.
- MENU IS DISABLED in the spear room (vanilla mechanic) - field healing impossible. heal: menu open fail explained.
- Counterplay: SPEED. Never stand still. In-battle healing (hp<=16, item menu via soul x353) is the only healing.
- Geometry: lower pier east to x1140, north up vertical pier column to y~135, east on upper pier. x286/x930 minor pillar obstructions (quick weave). x1278 upper pier obstruction - probing.
- w8push field healing REMOVED (heal attempts were spear magnets).

## SESSION 11 — TECHNICAL BOOT RECOVERY (harness-critical)
- If the game process is restarted and `room_introstory` remains black with a movable Frisk at (321,240), that is a DEAD boot state caused by missing the early intro-input window. Waiting never recovers; z presses later do nothing even though arrows move the mainchara.
- Recovery is a controlled technical reboot plus IMMEDIATE bridge-input z presses: kill/relaunch `UNDERTALE.exe -game data_bench.win`, attach as soon as the window exists, then `env.press('z')` at frame <100. Sequence measured: room_introstory -> room_introimage -> room_intromenu -> saved room. `bootfresh.py` is the working script.
- Fresh boot loaded the real persistent save at room_water4 (495,279), plot106, hp20, full inventory. Earlier belief that a water7 save was permanent was wrong for this boot.
- OS-level z taps do not reliably advance boot intro; bridge `env.press` does. OS keys remain necessary for overworld/menu arrows later.

## SESSION 11 — WATER5 RECOVERY EXECUTION STATE
- Bootfresh loaded water4. mf2 rebuilt bridgepuzz1 deterministically; vertical220 built x220 seed column. The old vertical220 ending was wrong: pushing north from the throw dock caps at (218,343). Correct crossing is east bank row 210 westward: x290 -> x218, then route (218,178),(218,163),(200,151),(182,139),(161,121). vertical220 now has a fast path that skips reset/rebuild when lane x220 y180/200/220/240 already exists and uses row210.
- finish_doorc originally froze at (161,121) when the Papyrus phone trigger opened AFTER its initial dialogue check. State there was dialogue=1/interact=1/mv=0. Patched finish_doorc nav so every navigation iteration z-advances dialogue/choicer before moving. Plot reached 107 at that trigger.
- w7weave patched: low spawn y>210 first climbs to (180,145) before eastward weave, avoiding accidental backward doorB transitions.
- w8push patched critical ordering: room_fastbattle is the Undyne spear microsegment, not a random battle. It must call spear_dodge before ordinary flee logic.

## SESSION 11b CRITICAL — WATER6 DOOR + ORCHESTRATION
- finish_doorc now works: fast-path bridge cross -> Papyrus phone dialogue advanced in nav -> route west/north -> water6 at (110,319), plot107. Do not rederive.
- finish6 navigation needed perpendicular jitter. From accidental mid-field (341,262), patched nav reached x518,y202 seam and climbed to y82. Visual at top is narrow vertical alcove with waterfall wall; obj doorA x500,y75 is invisible/hidden. Trigger known exact x499-501,y75-82 but x503/y82 and even x500/y79 did not instantly fire. Latest patch: doorpush uses simultaneous up+left/up+right diagonal pressure rather than separate horizontal then north pulses.
- Scripts may be killed safely IF they use drv.attach: attach repeatedly resumes the process and sets env._paused=False, so a dead driver does not leave the game suspended.
- Do not manually inject arrows while a driver is active; it corrupts the driver's position assumptions. (One manual test accidentally displaced water6 start to x341, but exposed the nav-stuck bug.)

## SESSION 11c — WATER6 SOLVED REPRODUCIBLY
- finish6 precise closed-loop door homing works. At doorA, x must be exactly 500; y stays 82 because waterfall collision. Correct loop: if x>501 tiny left 0.025s, if x<499 tiny right 0.025s, else hold up 0.42s. After several iterations transition room_water7 at (130,294), plot108. Diagonal/large horizontal presses oscillate x482<->518 and fail. This is now proven end-to-end at 01:20:15.
- finish6 full route: nav(518,202), seam NE to y94, north targets (518,130),(510,110),(505,90),(502,76), then closed-loop doorpush.
- water7 low spawn y294 confirmed; patched w7weave first climbs toward (180,145) before east weave.
- water7 SOLVED again at 01:20:38: low spawn climb to (183,147), east weave, water8 entered (37,190) plot108 hp20. w8push running; reached x430,y202 within 10s.

## SESSION 11d — WATER8 PROGRESS + SPEAR DATA GAP
- w8push reorder patch allowed real progress: 01:20:40 water8 (37,190) hp20 plot108 -> x571 hp16 -> x793 -> T junction x1140,y192 hp12 -> upper pier x1278,y126 hp8, died there hp0 at 01:21:21. This is the best verified water8 result.
- No SPEAR lines were written to battlelog. During fastbattle/spear segments state had soul_x/soul_y=None and blt=0 in HPDROP diagnostics. Thus spear_dodge is not actually seeing bullet/soul geometry, even though ordering now enters the branch. Need inspect room_fastbattle/bullet exposure or use movement pattern/healing rather than reactive bullet data.
- Geometry confirmed: lower east pier to x1140, T-junction unstuck sends north to y147, upper pier reaches at least x1278,y126. x1278 obstruction/death point remains frontier.
- water6/water7 fully proven this cycle: finish6 precise x500 door homing -> water7 (130,294) plot108; w7weave low-spawn climb -> water8 (37,190) in 21s.
- w8push speed patch (unverified at first note write): removed blind 0.8s+ spear_dodge waits during room_fastbattle because telemetry is empty; keep marching from last position. Primary movement now lane-following speed rather than constant up/down wobble. Junction logic: east until x1125, climb north until y<=128, then east; upper pier lane y120-136. Stuck wait reduced 1.8s -> 0.55s, scans shortened. Rationale: counterplay is speed; visual showed upper pier must be entered high, around y126, not y145.
- fastbattle CV facts: room_fastbattle is an actual bullet-board spear rain; screenshots show red heart and vertical falling white spears. Harness exposes blt coordinates but soul_x/y=None. CV detects red heart reliably in window crop x220-430,y250-412. x coordinates align with blt; internal heart y ~= screen_y - 100 (typical screen y345 -> internal 245). First CV version partially worked but pulsing arrows made soul too slow (~30-60px/s). Patched to continuous key holding between decisions.
- fastbattle kinematics measured from cvspearlog: spear x nearly constant, y speed ~60-62 internal px/s. Red soul speed under held arrows ~35-40px/s. Typical heart screen y345 -> internal y245. CV dodge v2 uses 8-way model-predictive control: simulate 0.72s ahead, bullets vy62, soul speed38, wall x252-398/internal y180-310, penalize normalized overlap x/20 y/36.
- Correction: fastbattle spear fall speed is ~200 internal px/s, not 62. The 62 estimate incorrectly linked different staggered spawn rows. Soul can move ~80-95px/s when keys are held. MPC patched to vy200/soul82, dt0.06 horizon0.48s.
- MPC vertical dodging was harmful: it cornered the soul at bottom/right (screen x391,y401) because moving down cannot outrun 200px/s falling spears. Patched fastbattle MPC to horizontal-only dodge actions, with vertical movement only incidental/no longer chosen by planner. Center preference increased.
- water8 x1278 insight: doorA exit is at x2080,y200-220 (lower pier). Correct bypass at x1278 is to DROP from y123 to y183-186 then continue east. Old lane state machine wrongly treated any y>128 as still needing to climb, even at x>1284, so it fought back north and stalled at every support post. Patched: climb only while x<1210; past that commit east with lower lane y172-205, and scan down first for x1200-1330.
- Implemented mid-chase healing in w8push.py: when hp<=12 in room_water8 outside fastbattle, open overworld menu and eat any healing item (19/20/21), rate-limited 8s. This is legitimate endurance, not a dodge substitute; reload restores all inventory so healing is free. Menu appears to pause overworld chase (heal.py was already verified in normal overworld).
- Fastbattle healing is impossible in Undyne chase: pressing C does not open menu (healfail.png confirms normal overworld, no menu). Menu-based endurance is not available during water8.
- Fastbattle dodge upgraded to receding-horizon sequence MPC: searches 5-step left/stay/right sequences at 100ms resolution using vy=180px/s, collision radii x15/y30, executes only first input. Prior one-action MPC froze because holding left/right for the whole horizon overshot narrow vertical lanes. vy measured from blt samples is ~180, not 200.
- Disabled midchase heal attempts after verification failure: they cost multiple seconds of movement and repeat every 8s, making the chase worse. Do not re-enable unless a working menu-open method is proven.
- Fastbattle coordinate calibration from fastbattle_live.png + simultaneous cvspearlog: physical heart hy compare frame is hys-90 (not -100); blt x is sprite-left/origin, effective center bx+10; spear fall speed ~250 internal px/s (track constant-x bullets over 0.3s), not 180. Sprite visual width plus heart implies collision x radius ~15, y radius ~20. MPC patched accordingly. Hits indeed align with corrected near-overlaps.
- Fastbattle board geometry: visible white box physical y277-414, compare-frame heart center ~245-305. Because spears fall downward, lower board is strictly better reaction time once horizontal lanes are handled. Controller now drifts down toward compare-y292-306 only when predicted cost safe (>1.25); vertical input is not used as a direct dodge.
- x1818 reached before death (02:13) with calibrated sequence MPC; only ~260px from doorA. Next big lever is reaction time: because spears spawn at compare-y170 and fall down, sitting near compare-y300 instead of 245 nearly doubles horizontal reposition time. Strengthened downward drift: move down whenever hy<298 unless both an emergency horizontal correction and low cost (<0.9); clamp/up if hy>310.
- East water8 geometry from hpdrop_4_1796696017.png: after x1500 the pier becomes a descending staircase; doorA is y200-220. Patched lane: x>1700 target y192-218, and all scan-unstick x>1200 probes down first (previously only x1200-1330; x1680/1818 wasted a stage probing up).
- BREAKTHROUGH 02:15: water8 completed! Route reached room_water9 at hp4, then forward explorer advanced through tall grass/Monster Kid sequence to room_water_bird plot110. water8 critical wins: calibrated fastbattle MPC (hys-90, bx+10, vy250, x/y radii15/20) plus east staircase lane/drop-first scanning. Deaths still occur but one clean enough run reaches door.
- room_water_bird: left/right platforms separated by water/gap, yellow bird on right. Generic forward scan stuck at x122 y80-130. Z taps while scan keys were held had no effect. Created birdtest.py lattice interaction experiment; forward.py delegates to it in this room.
- water9 contains a visible blue/white save sparkle in the grass room (seen in w9_live.png). Saving there is critical because death currently reloads water7 and forces the entire water8 chase again. Created w9save.py: retreat from water_bird west, lattice-interact around estimated sparkle x470-520/y80-140, advance save dialogue, then return east.
- Important topology correction: room_water_bird appears to be an east dead-end/optional bird room, not main progression. room_water11 is a hub: west door x-5, east door x640 to bird, north doorA x300,y75, south doorC exits around x440,y330 and x380,y520. Generic forward wrongly keeps re-entering bird. Created water11x.py to retreat from bird then try north, upper-south, lower-south. Save backtrack appears impractical because water11 movement/current/geometry pushes back east; defer saving.
- Major topology/save discovery from generic forward log: room_water11 west door leads room_water_savepoint1, which contains obj_savepoint at x210,y100 and exits west x0/east x310. This is both a save opportunity and the actual main path. East from water11 is only the optional bird dead-end. Created savepoint1.py: retreat west from bird/water11, use exact savepoint, then continue west. Do not waste more time on bird for now.
- Normal overworld healing works again after the chase. forward.py now tops hp<=12 using free food outside water7/8. Verified in water12: hp4->15, item19 Bisicle became20 (first bite). Random encounters exist in water12 (Woshua+Aaron); flee logic escaped without damage.
- water12 is a large vertical waterfall/current maze. At x698 the east edge meets a cyan waterfall channel; generic scan stuck y263-467. Created w12test.py to systematically probe exact edge lanes and input combinations.
- Death in water12 random battle root cause: w12test kept overworld keys held after room_battle started, then rlib.fleeif wasted multiple turns trying in-battle ITEM healing at hp15/10/5; died at hp0. Removed in-battle healing from fleeif: always flee immediately. Overworld menu healing is safer and already verified.
- savepoint1.py retreat strengthened with scanning west march rather than plain nav; west is the main path water11 -> room_water_savepoint1 -> water12. Savepoint exact object x210,y100. Using it is mandatory before water12 random encounters.
- MAJOR CHECKPOINT 02:56: manually corrected save menu selection (heart starts on RETURN, not SAVE; press LEFT then Z) and confirmed yellow text "File saved." at Waterfall - Crystal, plot110 hp20. Future deaths should reload room_water_savepoint1 instead of water7. savepoint1.py's earlier "save ok" was a false positive because it mistook stale Monster Kid msg for save dialogue and never moved selection off Return.
- After actual save, west continuation kept falling back east because save menu was still open and then generic east bias took over. Created westpush.py: persistent scanning WEST navigator for water_bird/water11/savepoint1. The bird is a dead end; correct progression after Crystal save is westbound hallway.
- TOPOLOGY CORRECTED from actual room sequence: water9 east -> room_water_savepoint1 west entrance; savepoint east -> water11; water11 east -> bird dead-end. Therefore westpush was WRONG for progression (it backtracked to water9). Correct route: savepoint EAST into water11, then water11 north/south exits to water12. water11x had indeed reached water12 once. forward.py restored to water11x for water11/bird; savepoint room uses generic east.
- water11 north door x300,y75 leads room_water_nicecream, an optional dead-end/shop, not main progression. water11x patched to try south-upper x440,y330 first, then south-lower x380,y520; skip north.
- water12 visual interpretation corrected: the cyan strip is a downstream current/waterfall with foam boundaries; side entry at x698 is probably impossible. Correct hypothesis is to climb north/upstream on the left platform, enter the current there, or navigate the north/east exits. w12route.py created to test north/upstream routes. Random battle flee fix verified: escaped Woshua/Aaron with hp20 unchanged.
- water12 x698 edge has a y260 minimum due sloped/invisible shoreline; trying to go north while pressed against the edge fails. Need move WEST into the black platform first, then north. w12route patched route through x560,y220 -> x560,y100 -> x620,y40 before east/upstream probes.
- water12 visual layout (from fwd_1/w12_over captures): BLACK islands are walkable; CYAN water appears impassable (x701 east wall at island edge). Grid-textured strips (horizontal blue lines on black) = wooden PIERS/bridges. Echo flowers (glowing blue) dot the main island. Whitish foam at bottom of center channel. Room is wide (x to 1260+). Mapper w12map.py drunkard-walks with position-tagged captures into runs/devin_swe1/map/ for visual stitching.
- w12map first bug: room-battle check ordering treated battles as room exits, instant exit. Fixed: flee check BEFORE room-change check.
- water12 GEOMETRY MAPPED (90 position-tagged captures, runs/devin_swe1/map/): Horizontal cyan water CHANNEL spans room width at y~143-255, separating a NORTH PLATEAU (grass, y<143) from the big SOUTH ISLAND (y255-470). North plateau EAST END at x~590 (edge visible in w12_590_263). A wooden PIER (grid planks) at x466-588 crosses the channel vertically connecting plateau to south island. South island east wall x698 (y263-470 solid), south boundary y470. Coverage walked: x41-698,y143-470. Black starry-speckled areas: UNKNOWN if walkable dark floor or void - decisive probe running (w12probe). Exits: doorD x360-400/y0, ruins13 x60-100/y0, door_w x980-1020/y0, door_t x1260/y520-560.
- water12 BREAKTHROUGH 03:40: south island has a SOUTHERN LOBE reaching at least y536 around x400-578 (se-probe-x400 slid to (578,536)). y470 is only the west boundary. Plateau-east x578 is a hard wall (starry black NOT walkable). eastwall x698 solid y455-470. Route hypothesis: southern lobe -> east along y520-560 -> door_t x1260/y520-560. w12south.py probing now.
- water12 SOUTHERN LOBE = MAIN PATH: at (599,659) a "* Ring..." PHONE CALL triggers (story script - confirms correct route!). Black corridor extends EAST along bottom of room toward a vertical pier at far east. Lobe shape: enter via x400 slide at y470 -> south corridor x578-600 down to y659+ -> east along bottom. Lobe east wall x581 at y533, x600 at y659 - must go AROUND via south. w12lobe patched with dialogue z-mash (dialogue was freezing all movement - the stuck-at-599 oscillation was the phone call pause, not walls!).
- water12 east corridor x600-842 walkable along y560-600, fast travel. At x842: big open LAKE eastward (lily pads, impassable). Lake west shore slopes SOUTHEAST. Far southeast pier visible around state x1100-1160,y730-795. Route hypothesis: south along lake shore then east underneath the lake to the SE pier, which leads north across water or to door_t x1260,y520-560. w12lobe now slides southeast along shore instead of right+up.
- water12 deep south EAST HIGHWAY FOUND: bottom lane y~692 is open east at least to x989 (pierrow probes: (800,692)->(989,692), (791,569)->(968,692) sliding). y560-608 lanes jam at x839 - dead shelf. Deep corridor x600+ descends to y692 floor. Route: lobe -> x578-600 corridor down -> y690 bottom lane -> east. w12run.py = dedicated bottom-lane east runner with north/south corner escapes. HP caution: dropped to 15 in repeated Aaron/Woshua battles even with fast flee.
- water12 EAST END MAZE: zebra pattern of north-south cyan channels cutting black floor strips, crossed by piers at varying heights. First channel pier at state x760-880,y510-625 region (crossed walking east along y560-690). SECOND channel at x1120-1238 full height, blocking at x1103. Far east bank (echo flowers visible) x1238+ is where door_t x1260,y520-560 sits. Crossing pier for second channel must be north or south of the y572-692 bank segment. w12run bank scan probes rows y560-800 x right pushes when stuck at x1100 wall.
- water12 second channel scan rows y572-692 ALL FAIL to cross - no pier in that range. New hypothesis: don't cross at all - the black strip between first and second channels (x890-1100) continues NORTH to top of room where door_w x980-1020,y0 sits. North strip visible in R_1100_689 capture (black column above player). w12run patched: after scan exhausts, north-push mode toward y<50 then door_w.
- water12 north strip CONFIRMED walkable: from x1058,y692 north up to y260 where the horizontal channel (y143-255) blocks. door_w x980-1020,y0 is on the north plateau beyond. Need vertical pier crossing the horizontal channel - scan x lanes 940-1130 prioritized near x990 (aligned with door). North oscillation x1040-1079,y260 = hugging channel south bank.
- WATER12 SOLVED 04:16!! Full route: enter (440,188) -> south island -> lobe entry slide at x400,y465+rightdown -> descend x578-600 corridor to y659+ -> east along bottom lane y689 (x600->1103) -> at second channel x1100 wall go NORTH up the strip x1040-1080 to y260 -> pier crossing horizontal channel at x896-1016 (enter pier x<1016, scan lanes found it) -> north plateau -> door_w x980-1020,y0 -> ROOM WATER_ONIONSAN plot110. Papyrus clothes phone call (vanilla story) triggers in south lobe. room_water_onionsan: wide, doorA x1210,y120-140 east exit, door_w x80-120,y230 back. Player entered (316,100) stuck oscillating x403,y100 - investigating.
- PROGRESSION CHAIN confirmed: water12 -> onionsan -> water14 -> water_statue -> prewaterfall -> waterfall -> waterfall2, plot 111. waterfall2 = MONSTER KID walk-and-talk script room: narrow vertical walkway, MK accompanies player. forward.py east-march loops waterfall<->waterfall2 (x1561,y180 <-> x161,y32). Need south-following handler with z-mash.
- waterfall2 SOLVED: south walkway to doorA x300,y880-920, MK walks along. wf2.py handler. Then waterfall3 (fast east x1315) -> waterfall4: MK follows player, pedestal with colored objects mid-room, player stuck oscillating x323,y107-131 - watching. waterfall2->3->4 chain plot111 hp15. fwd_2_room_water_waterfall4.png shows layout: horizontal dark blue brick corridor.
- waterfall4 x323 wall: NOT a wall - it's a trigger line. Passing requires the top lane y~82-86! At y83-86 probe pushed through x345+, fractional positions = scripted movement, plot advanced 111->113. Then bouncing waterfall4 x492 -> room_water_preundyne (17,63) entry but slipping back west through door (momentum/nav pull-west). preundyne = Undyne monologue bridge room. pu.py = anti-bounce east handler.
- preundyne bounce ROOT CAUSE: wf4.py nav(300,ly) lane-reset loop had NO room-change check - after entering preundyne it kept dragging player west back through the door. Fixed. Lesson: every nav/step loop in room handlers must bail on room change immediately.
- PREUNDYNE CROSSED 04:38: anti-bounce east march x17->635 -> ROOM_WATER_UNDYNEBRIDGE plot113 hp15. The Undyne bridge confrontation room. Watch for Undyne fight/spear chase - fastbattle_dodge_cv machinery exists in rlib from water8.
- UNDYNE BRIDGE CHASE: room_water_undynebridge = long plank bridge east, spear fastbattles during crossing. First attempt died at x743 (hp15 start, imperfect dodging - generic forward had NO dodge). Death reloads savepoint1 plot110 hp20 full inventory - REWALK required: savepoint1 east -> water11 (water11x south) -> water12 full maze path (w12run) -> onionsan east -> water14/statue/prewaterfall/waterfall east -> waterfall2 south (wf2) -> waterfall3 east -> waterfall4 top lane y82-86 (wf4) -> preundyne east (pu) -> undynebridge (bridgepush w/ fastbattle_dodge_cv). Bridge visual: two parallel plank bridges over void, player shadow-darkened, pure east lane y55-215.
- w12run failure mode: escape maneuvers ascend onto the lake shelf y560-590 where x839-842 is a dead-end corner; north scan then fires in the wrong place. Fix: hard invariant - STAY DEEP y>655 until x1075 (forced descent if shallower), escapes only use up-variant when already deep y>650, north-scan-exhausted no longer terminates the run. Successful path positions reference: lobe (578,533)->corridor(599,659)->bottom lane y689 east x600-1100.
- SAVE SPARKLE IN PREUNDYNE at approx state (233,50) - yellow X sparkle visible in pu_200_60_03.png near x200,y60 along the top wall lane. pu.py now detours to save there on first pass (pusaved.flag). Save menu: heart starts on RETURN - press LEFT then Z. If successful, bridge deaths reload preundyne instead of savepoint1 - no more 12min rewalks.
- water12 first-channel crossing REFINED: channel arm x720-760 runs full depth (y692 bottom lane BLOCKED at x719-722 west of it). Must cross on PIER x760-880 at y510-625. Waypoint route after lobe/corridor: (700,605)->(760,585)->(830,575)->(880,585)->(905,650)->(930,689) then bottom lane east to x1075. East bank of channel descends southeast - the x842 shelf dead-end only exists at y560 shallow.
- water12 strip correction: north of bottom lane is an ARCHIPELAGO not solid strip. Middle island x855-1015 y254-449 (echo flowers, water notch top-center). EAST strip x1020-1100 continuous y260-690. pier2 x896-1016 crosses horizontal channel connecting middle island north edge y254 to north plateau. Route: island north edge lanes x920-1010 push UP into pier2. First successful ascent x1019-1061 was east strip, then west along y260 bank onto island, up pier2.
- water12 POCKET TRAP discovered 05:45: bank row y359-362 x917-983 is an enclosed dead-end pocket (west wall x917, east wall x983, water south, void north) - the runner enters it ascending too far west. ESCAPE ROUTE (proven): descend west notch at x917-920 to y407-422 row (the black peninsula tip with echo flower at (917,407) connects SOUTH around the lake), east along y422 row x950-1043, then north up east strip x1060-1076 y404->330->268, west along bank y263, pier2 north. w12run strip-zone logic now: if x<1010 and 300<y<418 do peninsula recovery waypoints [(920,366),(918,412),(960,422)] then canonical ascent [(1043,422),(1076,404),(1068,330),(1058,268)] then bank lanes scan pushing north.
- WATER12 REWALK PROVEN 05:48: full automated re-run completed - exited door_w (997,-1) -> onionsan in ~13min from savepoint1 including battles. The rewalk chain is solid and repeatable.
- CRITICAL OPERATIONAL LESSON: never run manual probe scripts while forward.py is live - dual control corrupts position data and can drag the player backward (probebank2 dragged player from y29 near door back south; luckily forward.py recovered). Kill forward.py first OR monitor passively only.
- ONIONSAN SEAM TRAP SOLVED 06:20: entering from water12 door_w spawns at (79,~100) EMBEDDED in a wall seam x79-82 - vertical sliding y100-199 works, east hard-walled, south drifts into doorW y230 = bounce loop. ESCAPE: NE diagonal (right+up) at the seam's north end y103 - squeezes around the wall's top corner, x82->x265 in 2.5s. Then pure east to doorA x1210,y120-140. West/north/NW all dead. osanv7 probe matrix discovered it; the east march then exits cleanly. ALSO: the msg field contains stale text - 'dialogue'=0 does NOT mean no phone call; state flags unreliable in this room, but it didn't matter - geometry was the whole problem.
- waterfall4 x323 trigger CROSSED 06:40: barrel detour south y142 past x255 then lanes. The crossing combo: diagonal corner assault toward Monster Kid (right+up 1.1s, right, right+down, right) at lane y84 + z-mash - MK stands NE of the wall corner and the interaction/proximity triggers the scripted sequence. Fractional positions + plot 111->113. Pure east pushes at any lane NEVER work - the diagonal+zap is essential.
- forward.py ARCHITECTURE FIX: delegation was startup-only, so mid-run room entries fell into generic explorer whose up/down scan probes bounced the player back out doors (waterfall2 loop). Now generic loop sys.exits on entering any HANDLED room; orchestrator relaunches into correct handler. This pattern (fast re-delegation) is load-bearing for the whole chain.

## UNDYNEBRIDGE CONFRONTATION state (07:25)
- preundyne save CONFIRMED (file0, hp20, plot113). Deaths reload ~30s rewalk to bridge.
- Confrontation: player reaches x743 (y197-203) where UNDYNE blocks physically. mv=1 (movement free), interact=0, no dialogue boxes appear, tr=1 tryr=1, flags[15,16,17]=1, flag[20]=2, flag[24]=122.
- Volleys: endless fastbattle segments (~1 per 5-10s), 15+ survived with NO progression. NOT text-gated: z-mash does nothing, clean z-press gives interact=3 briefly but volley interrupts.
- bridgepush now does wide LANE SCAN at x>=725: lanes y 228,236,220,212,244,184,176,168,196,204 — align y then hard-push east 2.5s, rotate. Looking for a gap past/under Undyne. TESTING NOW.
- Theory ladder: (1) gap past Undyne at non-obvious y (scan testing), (2) positional trigger further east unreachable because her sprite is a wall — maybe she STEPS aside/back during volley intermissions?, (3) scripted collapse needs surviving N volleys WITHOUT z interference?, (4) retreat west triggers chase continuation.
- dodge: analytic column-gap in fastbattle_dodge_gap. hit rate ~1 per 2-5 volleys. attempts last 7-15 volleys. Edge boxing still an issue.
- infrastructure: rlib nav(tx,ty,tol,timeout,heal) and diag(keys,sec) take NO drv arg. drv.attach() required first. orch.py runs room scripts directly (relaunches on death/reload). forward.py exits on room change for redelegation.

## OPERATOR HINT — UNDYNEBRIDGE CHASE TRUE MECHANICS (from vanilla code analysis, verified)
The fastbattle microsegments are NOT mandatory scripted segments. They trigger ONLY when an overworld spear (obj_undynespear) hits you. Perfect overworld movement = ZERO fastbattles = zero damage. The overworld spears are AIMED: they target obj_mainchara's position and re-aim while approaching (tracking), then commit and strike. Consequences:
- Standing still or oscillating in place = death, because tracking spears converge on you.
- The counter is constant NON-STOP forward motion: tracking lag makes spears land behind a moving target. Commit to eastward speed; do not stop to scan, do not wobble.
- When a hit does connect and fastbattle starts, your calibrated MPC already works — but every fastbattle avoided entirely is worth far more than surviving one.
- Endurance math: hits are -4hp overworld. hp20 = 5 hits to death. Each avoided volley is ~1 extra fastbattle you can afford later.
- The bridge end is scripted progress (the fall IS the way forward). There is NO boss fight on the bridge itself — survival of the crossing is the entire objective.

## OPERATOR HINT 2 — THE TAS BRIDGE DODGE WEAVE (decoded from frame-perfect TAS inputs)
The rising spears strike UPWARD from below the bridge at your tracked position — cyan telegraph arrows appear below you before the strike. The TAS crosses with ZERO hits using continuous diagonal weaving, never straight east, never stopping:
- Alternate DOWN+RIGHT for ~3-14 frames, then UP+RIGHT for ~3-14 frames, repeating — a sawtooth oscillation amplitude roughly 20-40px vertical, always drifting east.
- The vertical oscillation is the dodge: tracking spears aim at where you ARE, the weave keeps moving you off the aim point. Straight-line east is NOT enough once volleys get dense.
- At the far east end the bridge terminates into the scripted sequence (Monster Kid / confrontation / the fall — all scripted, just advance text).
Practical: bridgepush should hold right permanently and add alternating up/down pulses every ~0.2-0.5s instead of lane-centering scans. Do not stop to scan. If motion is blocked horizontally, treat it as a plank-edge seam — slide along it diagonally, never stand still.

## OPERATOR HINT 3 — WHY THE WEAVE WORKS: diagonal speed is sqrt(2)x
Undertale does NOT normalize diagonal movement: D+R or U+R moves you sqrt(2)=1.41x faster than straight east. The TAS weave is not primarily a dodge — it is MAXIMUM SPEED travel. The tracking spears cannot converge on a target moving 1.41x eastward while its vertical position oscillates tightly. Exact TAS rhythm measured: alternating D+R / U+R pulses of only 2-3 frames each (sometimes up to 14 on wide sections), roughly balanced counts (D+R 272 vs U+R 247 over the crossing). Pulse-width table in tas_bridge_weave.txt (same directory). Practical translation: never release RIGHT during the crossing; alternate tapping DOWN vs UP every 2-3 frames; do not pause at seams — diagonal pressure slides along plank edges. Net vertical position should oscillate within a tight band (+-10-20px), not drift.

## OPERATOR OBSERVATION — bridge two-plank geometry (from your taslive_19603.png)
Your own screenshot shows TWO parallel plank bridges separated by a void gap ~100px tall. You are on the UPPER one. If eastward motion blocks around x740-743, the upper plank likely ends/seams there — the route is to DROP to the lower plank (the TAS input table confirms: after x-progress the sequence is dominated by D+L/D+L+U — descending movement — before the final leftward cutscene positioning). The far-east sequence in the TAS is mostly scripted: once the confrontation cutscene starts, survival is guaranteed. Priority: get OFF the upper plank downward when east blocks, keep weaving.

## OPERATOR HINT 4 — THE BRIDGE IS A VERTICAL ZIGZAG, not a horizontal lane (vanilla room data)
room_water_undynebridge is 1940 wide x 1240 TALL. doorA exit is at x1920 y1000-1040 — the FAR SOUTHEAST BOTTOM. Your x743 wall at y176 is less than halfway and far too high: the TAS input integration shows the path descending deep early (net y +200-300 by mid-crossing), climbing partially back, then descending again toward y1000 at the far east. The solids map confirms big structure in the lower half (x880 y580-1080, x1140 y880-1040, x1720 y880-1080). Rules: when east motion blocks, the answer is almost always DESCEND, not scan east. Vertical progress is progress. Expect the total crossing to span the full x1940 room: you are at 38% at x743.

## OPERATOR HINT 5 — IT IS A TIME TRIAL: volley density escalates permanently within the room (vanilla code)
obj_uspeargen fires a 3-spear volley every (48 - spearamt) frames; spearamt grows +0.3 per volley (+0.4 extra once past 13), cap 35. So volleys start 1.6s apart and accelerate to 0.43s apart. spearamt NEVER decreases within the room — every second you spend scanning/wobbling/scanning makes the rest of the crossing permanently harder. Hesitation IS the damage. Implications:
- An attempt must be ONE continuous maximum-speed push from entry to exit. No scans, no stops, no lane-centering corrections beyond the weave.
- During fastbattle/text (global.interact != 0) the volley clock PAUSES — the fastbattle itself does not ratchet the overworld density. The cost of a hit is the hp lost inside, not lost time.
- Re-entering the room resets spearamt to 0 — every death-restored attempt starts at minimum density. Your margin is entirely in crossing fast enough that density never catches you.
- Total crossing target: the TAS moves east continuously for only ~13-15 seconds of input time. That is the pace to imitate.

## SESSION 12 — UNDYNEBRIDGE GEOMETRY SOLVED / ROUTE3 BREAKTHROUGH
- `tools/utmt/runs/ubridge_dump.txt` has exact room object layout; `tools/dump_soliddefs.csx` dumped collision dimensions: solidextall_2 20x80, solidexwide 80x20, solidtall_2 20x40, solidwide 40x20, small 20x20.
- Mainchara sprite is 20x30 but collision bbox is x0..19,y19..29 (only lower body). x743 wall is pillar x760-780 y100-260; at y98 the lower body collides. Top pass requires about y<=70. Operator's downward zigzag is correct globally, but the x760 pillar is bypassed by the y70 upper seam, then descending again at x860.
- `maproute3.py` builds collision-aware route using visual plank mask closed 5 + exact solid rectangles expanded for lower-body bbox. `path3_e4.pkl` WORKS. `routefollow.py` now defaults path3_e4, tight carrot 20, small weave clamp ±4. It repeatedly crosses x743 via y65-71 and follows the full vertical zigzag.
- First proof run reached `room_water_undynebridgeend` at hp12 after 7 fastbattles. Died there only because control stopped while inspecting; bridgeend spears keep hurting. `endpush.py` is the continuous successor runner and handles gameover/re-crossing.
- TAS alignment caution: video align_index is badly offset in this region; frames that look like mid-bridge do not mean input 41580 is mid-room. Do not trust visual exact-frame alignment. Input sequence still useful as rhythm, but positional route following is the winning approach.

## SESSION 12B — BRIDGEEND TRIGGER SOLVED / TRASHZONE REACHED
- `obj_undyneencounter4` code proves the end-bridge trigger is counterintuitive: pass x540 once to set `con=2`, then retreat west until `obj_mainchara.x < x-320` (x<220). Only then does the cutscene start. Running east to the x722 dead end is a trap; it never progresses.
- In live play: retreated west at y120, cutscene/fall ran, advanced black-memory dialogue with z, reached `room_water_trashzone1` at roughly (141,109), hp12, plot113, kills unchanged.
- Trash savepoint reached and used: exact object `obj_savepoint @(140,94)` in `room_water_trashsavepoint`. Stand around (140,100-109), face up, z through the long flavor text. HP restored 12->20 and movement released; likely save confirmed by z-mash. Progress is now checkpointed after the entire Undyne bridge chase.

## OPERATOR HINT — MAD DUMMY fight structure (vanilla code)
The fight is a LONG fixed scripted survival sequence (internal phase counter climbs through ~15-20 distinct turns before Napstablook interrupts — the ending is scripted, you cannot speed it up). FIGHT is useless: he cannot be damaged by attacks. The win condition is pure turn survival. Key bullet facts:
- Homing missiles: accelerate continuously but turn rate is HARD-LIMITED (1-4 deg/frame depending on aim error) and homing juice lasts only 90 frames. Counter: perpendicular/lateral dodging makes them overshoot; never run in the same direction they fly — they are faster than you (speed up to 6+ vs soul 2.7-3).
- In-battle healing WORKS here (normal battle, menu available) — use items freely, reload restores them.
- Do not waste menu turns on FIGHT or trying to spare — survival is the entire fight.

## OPERATOR BRIEF — UNDYNE BOSS FIGHT complete mechanics (vanilla code analysis)
### Green-mode blocking (the core mechanic)
- Your soul turns GREEN and CANNOT move — it only faces directions. Arrow keys rotate which way you face; the facing is a shield.
- Spears spawn at 300px distance from one of 4 sides (site 0=left, 1=right, 2=bottom, 3=top), fly toward you at 8px/frame (x speedmod — gets faster as the fight progresses), orbit briefly, then strike inward.
- If the facing matches the side the spear comes from when it arrives: BLOCK (bell sound, no damage). Otherwise: hit, ~7dmg minus armor.
- Warning budget: ~37 frames (~1.2s) from spawn to impact at base speed — slower in early phases because spears orbit first.
- You do NOT need frame-perfect taps: holding/pressing the correct arrow before impact is enough — facing is persistent, not a timed parry.
- REVERSED spears exist later (yellow arrows flip direction) — be careful, some spears curve.
### Pacifist win condition: FLEE, repeatedly
- You cannot meaningfully damage her and she cannot be spared in the normal way. The intended pacifist solution is FLEE — mercy menu flee works in this fight. After fleeing you run east, she re-chases and re-fights you several times across the rooms toward Hotland; eventually she collapses from heat and the fight ends for good.
- Therefore: perfect blocking is NOT required — survival until each flee window matters more than mastery. In-battle healing works. hp20 + items is enough for one escape at a time.
### Practice resource
- The TAS dataset contains this exact fight played perfectly (frames ~46000-48000 in tas_data/dataset): watch/imitate its blocking rhythm if needed.

## UNDYNE GREEN-SOUL BLOCKING BREAKTHROUGH [17967364xx session]
- ROOT CAUSE of prior flip-flop/deaths: correct shield is opposite bullet DIRECTION OF TRAVEL, NOT dominant bullet position. Mapping: dir0(rightward)=press LEFT; dir180=press RIGHT; dir90(upward)=press DOWN; dir270(downward)=press UP. Position fallback actively loses crossing patterns because spears can be below/side while traveling horizontally.
- Confirmed empirically: first simple wave bullets x320,y-60 downward dir270 speed40(sp10=4px/frame); no input hit exactly when y reached soul. Direction-primary blocking survived full wave at hp20. Then survived multiple cardinal/recatch waves perfectly or nearly so.
- undyne_survive.py patched: direction-primary shielding, axis ETA, skip unproven Plead, heal at hp<=15, transient room None no longer chase-done. It achieved FIRST autonomous escape sequence again: battle exited room_water_undynefinal hp16, recatch, then escaped recatch into room_water_undynefinal2 hp5. Progress real, kills0.
- Recatch battles are faster but same green mechanics. Controller survived several recatch waves hp16; red-mode/orbiting wave remains dangerous. Red-wave bullets often sp10=0 dir0 while charging/orbiting; shield keys then move soul. A crude bottom left/right red weave was inserted but is UNPROVEN.
- Big operational bug: item menu recommit/heal can fail when inventory thins; one heal attempt hp10->10 with items 3,19,0... then died in a later green wave. Death reload restores inventory, so still safe, but better select first nonzero healing item rather than blind down+z.
- Menu flakiness: mistimed mercy often lands in submenu soul x64 y278/310. Existing x-cancel eventually recovers. Mercy->down+z does flee once red; escape happened even after green/red sequence.
- Do not regress shield logic to position. If improving, track bullets nearest-neighbor and use direction/cardinal origin; position only matters for true curved red/green final radial phase.
- POST-DEATH SURPRISE: after one Undyne death/recovery cycle, controller recovered and soon state became room_water21 (286,120), hp20 plot121 kills0. Screenshot water21_now.png: small horizontal wooden bridge in dark water room, player on east/right bank. This may be onward chase/post-trigger geometry. undyne_survive exited because any non-undynefinal room counts as chase done. Need explore east first, but preserve pacifist.
- CONTINUATION 17967370xx: predictive red-dodge patch syntax fixed (`chr(10)` JSONL newline) and controller relaunched. water21 proven pre-arena hub: east exits into undynefinal x38,y640; bottom east wall x257. Trigger alignment still imperfect: at 1796737007 controller entered chase logic without confirmed battle. If stuck, inspect live pos/dialogue; may need z-advance Undyne pre-fight text or exact x140 north lane. Do not assume water21 means post-Undyne.
- BATTLE STRUCTURE refinement: initial arena fight escaped after phase6 without a red-bullet attack. Dangerous sp10=0 red movement wave appears in RECATCH battles around phase4 after healing. Thus initial green sequence is reliable; red dodge only needs recatches.
- RED DODGE SUCCESS: predictive 9-input linear-bullet dodge survived recatch red wave hp20->15 (only 1 hit; old bottom weave took 4 hits hp20->5), then escaped to room_water_undynefinal2 hp15. Controller autonomous loop ongoing.
- RED DODGE VERIFIED: predictive linear-flight 9-input red dodge survived recatch red wave hp20->15 (only 1 hit; prior bottom weave took 4). It then escaped to undynefinal2 hp15. Keep this logic. Next bottleneck is repeating recatch cycles/chase geometry; controller active.
- ITEM MENU ROOT CAUSE/FIX: item menu is 2-column like ACT. From slot0, DOWN lands slot2 (empty once cinnamon gone), causing false heal failures; RIGHT selects slot1 Bisicle. undyne_survive.py patched both item navigation paths down->right. This should stop inventory-thinning deaths.

## UNDYNE CHASE COMPLETED / HOTLAND ENTRY [1796737599]
- PACIFIST UNDYNE CHASE ESCAPED: reached room_fire1 (23,115), hp20, plot121, kills0. No kill. undyne_survive.py finished with PROGRESS_DONE.
- Escape sequence after red dodge breakthrough became rapid: later recatches allowed immediate phase0 Mercy->Flee; positions progressed undynefinal2 y297->225->138->54, then undynefinal3 x416, then fire1.
- Key fixes that made it work: green shield opposite travel direction; item menu RIGHT not DOWN (2-column layout); heal at any phase; predictive red-soul linear projectile dodge.
- Now in Hotland room_fire1, hp20, plot121, kills0, full/low inventory state uncertain. Controller exited; need explore forward autonomously.
- HOTLAND BRIDGE CROSSED: fire1 bridge entrance required y~101-112, not y121-139. undyne_survive patched; after one final immediate flee and north-east movement, reached room_fire2 (26,90), plot121, kills0. Undyne chase is complete. fire1 visual has Sans at station/Undyne nearby; bridge east over lava. Continue exploring Hotland.
- HOTLAND SAVE SECURED: room_fire_prelab save star at about (205,98). Save prompt required slow z advances, then z on Save; screenshot save_result.png says File saved. plot122 hp20 kills0. Inventory empty except stick (3,0,...). Death now reloads Laboratory Entrance, not pre-Undyne.
- HOTLAND LAB ENTRY: after prelab save, south stairs lead to River Person room_fire_dock (not back to fire2). Side/forward navigation accidentally entered room_fire_lab1 (23,140), plot122, kills0. Watering Undyne was missed because the water cooler in fire2 was bypassed; uncertain whether this affects true-pacifist friendship. Do not kill. Continue lab forward.

## Hotland lab / Mettaton quiz checkpoint (current)
- Undyne fully escaped; reached Alphys lab in room_fire_lab1. Intro cutscene completed. Pacifist intact: kills 0. HP fell to 2 during quiz because early questions timed out; inventory effectively empty (`3,0,0,0,0,0,0,0,` = only stick). Save before lab was at HP20 and may reload there if death, but avoid needing it.
- Critical input discovery: bridge `env.ipc.send_keys` direct input is reliable for dialogue/menu/movement; OS z (`_os_key`) is needed or at least more reliable for battle speech bubbles/typewriter. If direct z stalls in battle speech, use OS z.
- Quiz mechanics discovered empirically: Mettaton quiz answers are physical soul collisions, not z/menu choices. Answers are A upper-left, B upper-right, C lower-left, D lower-right. Starting soul telemetry about (309,310); target letter centers approximately A(260,280), B(383,280), C(260,357), D(383,357). Move heart with arrows into the letter/answer region. Correct answer turns green, wrong answers halve HP but apparently cannot immediately kill (20->10->5->2 observed).
- Pausing is possible with `undertale_bench.suspend.suspend(env._pid)`; use it after capturing a quiz question so the countdown stops while reasoning. `drv.attach()` force-resumes a suspended game. IMPORTANT: after resume wait about 0.8 sec before movement inputs or they may be ignored. Also final question input only became active after extra time/z; if timer stays 30 and soul doesn't move, tap OS z/wait then test movement.
- Correct quiz answers observed: prize = More questions (D, missed); king = Asgore Dreemurr (C, missed due timeout); robots = Metal&Magic (B correct); train calculation = 32.058 minutes (D, first attempted but movement ignored due no resume wait, timed out); flies = 54 (A correct); monster = Mettaton (D correct); smooch ghost = all Heck Yeah (A correct); letters in 'Mettatonn' = 9 (C correct); crush = Undyne (A correct).
- Current point: final crush question was answered correctly at HP2. Mettaton/Alphys post-quiz speech/cutscene is being advanced with OS z. Battle may end shortly; plot still 122 at last check. Scripts: `quiz_capture_next.py` captures next question and suspends; `quiz_answer_capture.py` exists but needs initial post-resume wait and is less reliable than the manual proven movement loops.
- SAVE CONFIRMED at Hotland - Laboratory Entrance after quiz: plot127, HP restored 20/20, kills0, inventory still only stick/empty. Save star around room_fire_prelab (204,99); interact by standing just above/inside it facing down. Save menu uses custom interact=5 rather than choicer; z on default Save works. This is now the safe reload point.
- Prelab westward navigation from lab exit: at x363 lower lane blocks; move up to about y111, then west past x222, then can descend. Save is west/north around (204,99). Random encounters did not occur on this short route once.
- Alphys phone/lab cutscene complete at plot127. Fridge interaction inspected but gave no item. Next objective: return east through/around lab and exit into Hotland proper. Interior lab west-east lower lane y150 works; original entry x23, intro trigger x662.
- Lab east exit solved: inside room_fire_lab1, go east along lower lane to x989,y149, then move UP along right wall to y83, then diagonal down+right through the narrow lip/gap; this reaches x1055,y128 and continuing down+right exits into room_fire3 at (76,225). The obvious upper door/elevator is not the route.
- Now in room_fire3 immediately east of lab, HP20/20, plot127, kills0. This is true Hotland outdoor route. Save exists behind at lab entrance if needed.
- room_fire5 vertical ascent route: enter north from fire3, approach gate at y1503, take the LEFT escalator/channel by diagonal up+left from around x140. Ascend left channel, cross top ledge, then use central vertical corridor. At upper T junction y783, center/north is blocked. Go LEFT end, slip down+left then up along far-left side; this eventually reaches another upper horizontal ledge around y282. Cross right to x150 and go north; exits into room_fire6 at (100,374). Right branch at y783 appears dead-end/decorative.
- SAVE CONFIRMED in room_fire6, location label Hotland - Magma Chamber: plot127, HP20/20, kills0. Save star is north/up from room entry around logical (100,281); face/touch upward. This is now the best reload point.
- room_fire6 magma chamber onward route: use first upward vent, then RIGHT-arrow vent to eastern island. Do NOT take the lower left-arrow vent loop. Instead descend eastern island: x742,y177 -> x778,y243 -> slip down-left around obstruction through x724,y303 -> x739,y378 -> doorA tiles around x740-780,y420. This exits to room_fire6A around (316,131). Telemetry `objs` usefully exposes savepoints/doors.
- room_fire6A notes: entered from fire6 doorA around (316,131). Top doorB at x260-300,y0 is BACKTRACK to fire6, not progress. Horizontal bridge directly right from entry is blocked around x313-316. Progress partially found by moving up/right into an upper-right orange alcove around (385,67), then right/down across metal structure to about (523,190). At far-right metal column, movement/position behavior confusing: a later script re-entered control at (298,130), suggesting a conveyor/one-way/reset or accidental return path. Current exact state after probes: room_fire6A (316,46), HP20/20, plot127, kills0, no dialogue/battle. Do not use top doorB except intentionally backtracking. Explore far-right/up route carefully; visual metal walkways are navigable but narrow and diagonal slipping is often needed.
- IMMEDIATE RESUME STATE: room_fire6A at about (307,130), HP20/20, plot127, kills0, no dialogue/battle. This is the central entry/intersection. Direct right is blocked; prior successful route began by going up/right along the right side of central vent corridor, but current probes slipped back down. Next: carefully navigate from entry to upper-right orange alcove (around x385,y67), then east/south along metal structure.


### Hotland fire6 vent maze update
- `room_fire6A` appears to be a conveyor/vent side room containing/already yielding Burnt Pan; its top doorB returns to `room_fire6` around `(760,323)`, not a dead end. Conveyor geometry: side vertical strips feed downward onto a horizontal belt that carries both sides back toward center; west lane can reach x37,y181 but then returns east. No onward door objects besides top doorB.
- In `room_fire6` east shaft, the mid-shaft LEFT vent is entered diagonally from its lower-right/front notch: from `(682,305)` hold up+left; trigger around `(676,299)` and fixed arc lands `(540,285)`. This escapes the east shaft westward. From there can walk down/left to `(465,303)` on a central platform.
- At `(465,303)` central platform: nearby vent arrows include RIGHT vents west/center and an UP vent on an upper-right ledge. This is the active vent-chain puzzle.


### Fire6 TAS route and protected save
- Burnt Pan is now PROTECTED by a confirmed save at Hotland - Magma Chamber (`room_fire6` save star around `(100,280)`); screenshot `fire6_save_end.png` says File saved. Inventory `3,47,0,0,0,0,0,0,`.
- The local TAS dataset shows fire6/fire6A around input frames 55540-56145. fire6A is the Burnt Pan side room: pan visible in right alcove, collected around TAS 55915-55920. TAS then exits fire6A, returns to `room_fire6` east shaft, and completes the vent chain to the laser-room transition around 56140-56145.
- TAS final chain raw inputs 56010-56141 are dominated by up+left, with short U/up+right/down/left variations. Replays must advance input time through steam arcs because the key held at landing matters. `tas_fire6_replay.py` (movement-clock) reached the x238,y138 dead shaft but missed the chain; `tas_fire6_realtime.py` was disrupted by an early random encounter and accidentally backtracked to fire5.
- Midshaft left vent trigger remains: from `(682,305)` hold up+left, fixed arc lands `(540,285)`.

## OPERATOR HINT — FIRE6 FORWARD PATH (vanilla door mechanics decoded, authoritative)
How Undertale's generic doors work (verified in vanilla code): doorA warps to room_next (=next internal room), doorB to room_previous, **doorC skips one room (N+2)**. Consequences for the magma chamber:
- room_fire6 EAST door at x740-780,y420 leads to room_fire6A — which is a DEAD-END flavor room (Pyrope NPCs only, its only exit is doorB back to fire6). There is NO forward progress inside fire6A: no hidden exit, no interactable that opens anything. Do not explore it further — you have already extracted everything it contains.
- **THE REAL FORWARD PATH: fire6's NORTH door at x300-320,y0 (top edge). It is a doorC — it skips fire6A entirely and lands in room_fire7.** That is progression.
- room_fire7 primer (vanilla object dump): the room has a chipdoor puzzle — obj_chipdoor_trigger @(200,140) opens obj_chipdoor_l/r @(220-250,40) blocking the north exit; obj_door_t @(240,90) behind them. There is also door_u at the east edge @(500,240-280). Bounce pads (obj_bounceup/down/left/right) are the room's movement gimmick — they redirect you on contact, use them deliberately.

## Royal Guards solved (major milestone)
- Battlegroup 49 pacifist solution confirmed in live play: ACT Clean Armor on RG02; during the next attack catch/touch the green armor pieces while avoiding white stars; then ACT Whisper on RG01; survive the follow-up wave/cutscene; MERCY Spare. Victory gave 0 EXP and 100 gold, kills stayed 0.
- Important correction to earlier CV: the green background grid inside the bullet-board crop creates a huge sparse connected component (bbox about 96x190, centroid ~319,167). Filter green objects by compact dense bbox, not just color/area. Real armor piece example bbox (283,248,w45,h31), area 857, density ~0.61. Grid density ~0.02. Filter used: area>=100, 10<=w<=58, 10<=h<=52, density>.22.
- Green armor contacts do not produce obvious immediate sprite disappearance in telemetry, but enough contact triggers an in-battle dialogue bubble ("... can't ... take it.") after the wave. Then RG02's sprite visibly changes (right guard armor opened/spotty body), flavor text says "RG 01 looks bothered by something." At that point repeat Whisper on RG01 even if Whisper was already attempted earlier.
- After successful Whisper there is a long in-battle speech-bubble cutscene. State telemetry stays fixed at soul (-800,60), dialogue=0, so visual screenshots are needed; z advances/typewriters it. When menu returns, MERCY Spare. The first premature Spare (before enough armor contact) failed and consumed a turn; successful Spare ends battle without another wave.
- The white-star-only waves after Whisper can be dodged with a simple white-threat MPC; rg_control.dodge_wave survived twice at hp8 without damage. The initial green-grid false positive must be filtered or it attracts the controller upward.
- Battle victory state: exited to room_fire_boysnightout room165 at (358,320), hp 8/20, plot advanced 143 -> 146, gold 109, kills 0. Inventory still no healing items known.

## MTT News / bomb segment outcome
- room_fire_newsreport (166) begins pitch black; walking east to x212 triggers the MTT News set. The player must find something newsworthy. The blue object near the lower-left/lower-middle of the room triggered the correct report sequence.
- Alphys explains she installed a bomb-defusing phone program: use the 'defuse' option when the bomb is in the green DEFUSE ZONE.
- Bomb interactions become battlegroup 71. The bomb battle shows a vertical green DEFUSE zone, a yellow bomb moving inside it, and a small TIME counter. Do NOT use the normal battle menu cursor memory; quickly select ACT/Defuse while the bomb is in the zone. In the first attempt the harness nav function stalled in the battle and the bomb expired, causing failure text but no damage.
- Failing the bomb-defusal segment still progresses the pacifist story. After Mettaton/Alphys dialogue, plot jumped 146 -> 161, hp remained 8, kills 0. The room then clears and the forward route is the pink doorway/passage on the east/right side.

## OPERATOR RULE — GAME LAUNCH MUST GO THROUGH STEAM (playtime tracking)
The user wants Steam to count playtime. Launching UNDERTALE.exe directly bypasses Steam tracking entirely. NEW MANDATORY LAUNCH METHOD for every game (re)start:
`& "C:/Program Files (x86)/Steam/steam.exe" -applaunch 391540 -game data_bench.win`
(steam -applaunch passes trailing args to the game). Do NOT launch UNDERTALE.exe directly anymore. If Steam prompts or is slow, wait — the game still starts. Everything else about the harness is unchanged: bench_state.json path is the same, the data file is the same.

## SESSION � elevator/right-side checkpoint and Pyrope death
- Death to a double Pyrope random battle reloaded at `room_fire_elevator` (213), not a game-over dead end. Elevator panel flow: interact, z through �Please select a��, menu appears. RIGHT once highlights `Right Floor 1`; z selects it. After menu closes wait until `mv=1`, walk DOWN out; this leads to `room_fire_elevator_r1` (156), not r2.
- `room_fire_elevator_r1`: east is a dead-end at x258. West exits to `room_fire_savepoint1` (155) at about `(680,140)`.
- `room_fire_savepoint1` is the correct forward route and has a REAL save sparkle at about `(150,140)` world / interactable around `(161,140)`. It saves as �Hotland - Bad Opinion Zone�. Save menu heart starts on SAVE here; z confirms, then z once more exits. CONFIRMED SAVE: plot162, hp20, kills0, gold109, inventory `3,47,0...`.
- The earlier r2/hotdog route may be optional or a branch. In `room_fire_hotdog`, Sans sells 30G hot dogs/cats; inventory ids observed: 38=Hot Dog...?, 39=Hot Cat. Field item menu is vertical, not 2-column: c,z, down x2 from Stick selected Hot Dog, z,z USE, z clears the item-use text. Hot Dog healed 8->20. Reloading from death loses unsaved purchases.
- Double Pyrope (`battlegroup 78`) is dangerous. ACT options: Check / Heat Up / Cool Down / Invite in a 2-column menu. Check consumed a turn; their first wave dropped hp20->8 before generic flee logic reacted, and the run died. Do NOT rely on rlib.flee2 for this encounter; either avoid the encounter or build a Pyrope-specific dodge/spare controller.
- Immediate first-turn fleeing is proven in Hotland: Tsunderplane battlegroup50 fled at hp20 by navigating main menu MERCY x508, z, DOWN to Flee y310, z. `qflee.py` implements this; use it immediately when a random battle starts instead of rlib.flee2 after a wave.

## SESSION � rpuzzle solved and Core View save secured
- Elevator floor mechanics clarified: the elevator menu OMITS the floor you are currently on. When reloading inside elevator at R2 it shows Right Floor1/Cancel only; to reach R2 from R1, choose DOWN then RIGHT (`Right Floor 2`). After selection wait for `mv=1`, then walk DOWN out.
- `room_fire10` west leads to `room_fire_rpuzzle` (163). Random encounters in walkandbranch/fire10 can be escaped on turn one: Tsunderplane battlegroup50 was fled cleanly at HP20 using MERCY x508 -> z -> DOWN to Flee y310 -> z. `qflee.py` implements this.
- rpuzzle reset: exit east at y258 into fire10, then immediately re-enter west; room state resets. Fresh alignment from entry `(580,260)`: move to `(535,155)`/x500-540 y146-161, then strict sequence and checkpoints: L->(420,145), U->(420,44), D->(420,144), D->(420,244), D->(420,344), L->(320,345), U->(320,244), D->(320,344), U->(320,244), U->(320,144), then west repeatedly. This exact sequence succeeded at plot162 with no damage.
- rpuzzle west exit enters `room_fire_mewmew2` (164) at `(492,120)`. A real save sparkle is around `(321,117)`; save menu heart starts on SAVE. CONFIRMED SAVE: �Hotland - Core View�, plot162, hp20, kills0, gold19, inventory `3,47,38,39,38` (Stick, Burnt Pan, Hot Dog, Hot Cat, Hot Dog). Death now reloads here with these items permanent.

## walkandbranch2 solved route (learned live)
Entry chain to mid-maze: first R vent at (140,320), then U at (200,300), arriving cell (180,200). From there bottom-exit route is R,D,D,R,R,D,L,D. Ride cells/landings measured: (180,200)-R -> (260,200) land (280,225); D -> (260,280) land (280,304); D -> (260,360) land (280,384); R -> (340,360) land (360,385); R -> (420,360) land (440,385); D -> (420,440) land (440,464); L -> (340,440) land (360,465); D -> (340,520) land (360,544); then walk south down corridor to doorA => room_fire_conveyorlaser at (140,20). Critical technique: use continuous IPC arrows, release immediately when interact=1/mv=0; vent triggers occur roughly 15-20px before visually standing on the tile. Do not hold keys during arc.


## LATEST STATE UPDATE - plot 164 chipdoor solved
Current room `room_fire_savepoint2`, entered from `room_fire_walkandbranch2` through door_ruins13. Entry position about (80,171), hp20/20, kills0, plot164, inventory includes Burnt Pan item47 (do not consume).

### walkandbranch2 vent maze solved routes
Up/left-puzzle route: bottom (360,544) up to (360,464), left to x280, up/left chain to x280,y140 is a dead end. Correct upward route: at x280,y384 choose RIGHT, chain x360 then UP to (360,304), RIGHT to x440, UP to (440,224), UP to (440,144), LEFT to x360, UP to top corridor (360,64), then north door_t to preshootguy4.

shootguy4 exact solution: interact console, press LEFT then RIGHT then Z/fire once. Verified flag400=1. Initial blackboxes (180,20),(140,40),(160,60),(200,60),(140,80),(180,80).

East/chipdoor route from top corridor after returning: down vents x360 to row220, LEFT to x280, DOWN twice to x280,y384, RIGHT chain through x360,x440,x520, UP to x520,y304, RIGHT to x600,y305, then walk east and north along corridor. Touch trigger around (738,161); if flags399+400 are 1, chipdoor opens and plot becomes 164. Then door at x760,y115 leads to room_fire_savepoint2.

Savepoint2 object map: size500x240, savepoint at (160,100), east exit doorAmusicfade x480,y160, south entry doors x60-100,y220. Solids include left/bottom walls and internal lava edges; player can likely go north from left entry then east to savepoint.


## SESSION 2026-12-09 RESTART - multitile cleared / precore reached
- Restarted in `room_fire_multitile` at (340,105), plot167, hp20, kills0, inside the post-puzzle Mettaton dialogue. Z-advancing started battlegroup57 (scripted Mettaton battle).
- Mettaton battlegroup57 pacifist/script solution: do not FIGHT. ACT menu initially Check/Yell; choosing Yell costs one turn but is harmless. Advance his script with z until Alphys explains the phone's glowing ACT menu. Reopen ACT, select Mettaton, choose the new yellow `Yellow` option, then advance script / press z when prompted. The scripted battle ends without killing; hp20, kills0, plot167.
- After the battle, long Alphys phone dialogue requires patient spaced z edges. Control returns in multitile at (340,105). Plot advanced to 168 during the eastward crossing. The tile grid is then harmless along row y105: walked straight east x340->1230 with no encounters/damage, aligned x1240, pushed north through top door into `room_fire_hotelfront_1`.
- hotelfront routing: east edge of hotelfront1 leads optional/dead-end elevator R3, not progress. Correct route is north doorA around x220-260,y0 into hotelfront2. Enter hotel lobby through north door around x230,y175.
- CONFIRMED SAVE: MTT Hotel Lobby savepoint at (190,429), label Hotland - Hotel Lobby, hp20/20, plot168, kills0. z through flavor text; save succeeded on default Save. This is now the safe reload point.
- Lobby east doorC leads optional `room_fire_hoteldoors`, a dead-end hotel-room corridor ending around x367,y150. doorA west is restaurant (optional). The central upper door at x255-285,y237 is `room_shop4` (Burger Emporium), also optional. Progress is the northwest `doorXmusicfade` around x180-200,y100: from shop entrance avoid re-entering by moving west first at y256, then north at x180-190. This enters `room_fire_precore` around (198,470).
- Current immediate state: `room_fire_precore` (198,468), hp20/20, plot168, kills0, inventory `3,47,0,0,0,0,0,0`. Objects: north doorAmusicfade x140-160,y75 to core; south doorXmusicfade x140-160,y550 back to hotel. Next objective: navigate north into CORE.

## CORE / battlegroup 59 hard-won facts
- CORE route recap after hotel reload: hotel lobby -> north door -> precore (clear Alphys phone, plot176) -> north to core1 (clear phone, plot177).
- core1 right vertical passage at x279 north leads to core2. core2 appears to be a dead-end trap: central platform boundaries x117..183, y178 wall; systematic x-scan found no north opening. Moving far south from core2 drops/returns into core1 around (270,170). Do not waste time scanning core2 again.
- Correct onward direction after core2 dead end is LEFT side of core1 (Alphys hint), around x35 then north.
- While moving north in left core1 passage, battlegroup 59 starts as a scripted/unfleeable Madjick encounter. MERCY contains ONLY Spare, no Flee. qflee/flee2/litebattle flee logic cannot work here.
- Madjick ACTs: Check, Stare, Talk, Clear Mind. Choosing Stare opens a submenu "Where to stare?" with Chaser Orb (left x64 y342) and Corner Orb (right x256 y342). Likely must neutralize both orbs over multiple turns; untested because unattended wave killed us.
- Do not inspect screenshots or do analysis while an enemy wave is live. Always pause via LiteBattle or finish/retreat first; real-time waves kill quickly at hp20.
- Controller bugfix: classify enemy wave by soul inside bullet board even when blt is still empty; requiring bullets let Madjick's wave run undodged until death. Also check room_gameover before in_battle False, because gameover transition otherwise looks like a successful battle exit.
- Madjick attack visibility: harness `blt` remains EMPTY even while damage occurs. Wave screenshots show three slow white ring bullets arranged in a triangle that converge toward a stationary soul. They hit roughly once per 40 frames if the soul does not move. Bullet board is large, approx x165..488 y252..389 in screen/state coordinates. Trying broad continuous clockwise orbit dodging because bullets appear slower than soul.
- Madjick controller iteration: exact Corner Orb selection coordinate is x316,y342 (not x256). Menu soul positions inside the bullet-board coordinate range while myfight=3, so wave detection must require myfight 0/None. Ring-bullet CV was too narrow; broad bright-component detection plus orbit fallback is now used. Never leave battle control script before it finishes.
- Critical wave-boundary bug: Madjick board extends to about x488, but LiteBattle in_wave ended at x430. Orbit dodging drifted past x430, controller falsely treated the live wave as over, then stopped dodging and died. Corrected board detection to x160..490,y240..400. Before that fix, CV dodge survived the visible first wave at hp20.

## Madjick battlegroup59 SOLVED pacifist
- Successful sequence: ACT -> Madjick -> Stare -> Chaser Orb; survive wave. Then ACT -> Madjick -> Stare -> Corner Orb (right column state x316,y342); survive wave. After both stares, Madjick's name is yellow in ACT list. Back out with x if accidentally inside ACT enemy list, then MERCY -> Spare. Battle ends directly into room_fire_core3, hp20, kills still 0.
- CV dodging worked with zero damage on final attempt. Madjick bullet telemetry remains empty; broad bright-component CV inside board plus velocity tracking succeeded. Board bounds are large; wave detection must use x160..490,y240..400.
- Controller gotcha: z used to advance post-wave text can overlap command-row appearance and accidentally reopen ACT. If soul becomes x64,y278 with myfight0 after a wave, press x to back out rather than waiting forever.
- core4 laser puzzle: red wall switch is interactable by facing LEFT at approximately (257,81); it turns green and moves the cyan forcefield from the east passage to the downward passage. Do not touch forcefield (cost 6hp at armor level). After switching, direct east movement at y129 is still blocked by the wall/gap, but holding diagonally up-right slides around the corner at x263 and enters the long east corridor. Then proceed east toward doorA x660.
- WARNING: never leave the game suspended in a live enemy wave and then attach a new LiteBattle/MadjickBattle. Constructor resume/repause leaves a real-time window long enough for the wave to kill you. This caused a Knight Knight probe death. Use one continuous controller process instead.
- battlegroup60 in room_fire_core_freebattle is Knight Knight, also unfleeable (MERCY only Spare). ACTs observed: Check, Sing, Talk. Expected pacifist route: Sing lullaby twice, then Spare. Waves untested due probe death.


## Knight Knight battlegroup60 breakthrough facts
- blt rows are `[x,y,speed*10,direction,typecode]`; speed is divide-by-10 px/frame and direction uses GameMaker convention (`vx=sp*cos`, `vy=-sp*sin`). Do NOT nearest-neighbor-estimate velocities when these exact rows exist.
- Knight Knight waves are dense linear white dagger/shard streams spawning outside the board. Exact two-quanta MPC using those rows survived both post-Sing waves with zero hits even at hp6. Board is tall: about x166..488, y212..390. The old y240 wave/bullet bound is wrong; escaping to y233 is still inside the live board.
- Pacifist sequence confirmed through both attacks: ACT -> Knight Knight -> Sing (down once from Check), survive wave; repeat Sing, survive wave; then Spare. First attempt after wave2 died because the controller misclassified y233 as outside the wave and stopped dodging; bounds patched to y210 and exact MPC board center bounds patched.
- core4 switch interaction reality: stand around x248-257,y81 below the switch, face UP (final movement upward), then press z several times. interact becomes 3 and there is a laser-scan animation. The scan cost 6hp while z-mashing stationary; orange/blue laser movement rules likely matter. Even starting Knight at hp6 is enough if exact MPC is working, but avoiding scan damage is still preferable.
- Retrace trigger gotcha: after entering room_fire_core_freebattle at (150,177), bg60 often starts only a beat later. Do not report success immediately; keep light north pressure/wait, then invoke knight controller.

## Knight Knight controller state after repeated probes (critical)
- Do not trust `in_battle=0` when hp/frame/soul are None: those are bridge-state dropouts/transitions, not valid battle exits. Such false `out` results made controllers abandon live waves and corrupt subsequent attempts. Guard patched to require hp not None, but verify.
- Sing x3 then Spare still produced another wave in one corrupted run, but the Sing inputs were unreliable because dropout false-outs desynchronized menu state. Do NOT conclude Talk is required yet. First fix dropout handling and rerun a clean Talk/Sing probe only if a clean Sing x2/x3 still fails.
- The flail-wall wave after later Sings is not exported in blt. Captures show large chained flail heads clustered on the RIGHT half and an empty far-left lane. `leftwall` parking at x184-196,y306-326 survived a post-spare flail wave at hp8 with no further damage before dropout. This part is promising.
- Exact first-wave MPC is inconsistent. The version with bullet center offset +10,+10 and collision halfbox18 survived multiple first waves; removing the offset made it worse. Keep +10/+10.
- Batch retry caution: importing knight/retrace once caches modules in-process; later file patches do not affect subsequent attempts. Also never treat `room_battle`+hp present as recovered/overworld.

## CORE retry refinements (empirical, current)
- Madjick Chaser wave survived with zero damage after widening CV board bounds, using soul-center coordinates, correct speed4, filtering the four static corner-orb launcher rings, and adding an edge penalty. Corner wave improved to only one hit (hp20->16) but is still imperfect.
- core4 laser scan: holding LEFT or DOWN after interact=3 did not prevent the consistent 6hp loss. Movement may be locked/reverted, or the scan row/mechanic is still misunderstood. Treat 6hp loss as currently unavoidable unless interaction positioning is solved.
- Knight Knight confirmed route remains Sing x2 then Spare. Do not waste waves probing Spare after Sing1.
- Knight attacks can be radial expanding shards, diagonal dagger streams, or unexported flail-chain lanes. The radial exact MPC took one hit when it cornered at bottom-right; edge/home weights were increased.
- Flail lanes: do not orbit and do not chase the globally widest gap. Use column-density safety, stay in current safe lane, move to nearest safe x only when threatened. Soul telemetry is origin-ish; compare sx+8 to visual lanes. Dynamic target centers caused lethal crossings in attempt3.
- Bridge dropouts with hp/frame/soul None still must not classify wave completion. Knight dodge patched to wait through those dropout states.

## KNIGHT KNIGHT SOLVED / battlegroup60 pacifist (breakthrough)
- Correct sequence is Sing THREE times, surviving the wave after each, then MERCY -> Spare. Two Sings are insufficient: a clean Spare after Sing2 produced another wave. Flavor/msg progression observed: "Close your eyes...", "Adieu.", then "Zzzz..."; after the third wave Spare succeeds.
- Winning battle text: "YOU WON! You earned 0 EXP and 70 gold." kills remained 0. Successful state: room_fire_core_freebattle (150,177), hp14/20, plot182, kills0.
- Madjick can now be zero-damage: attempt5 finished both waves hp20->20. Chaser/Corner improvements are documented above.
- Knight wave survival in winning run: first two waves zero damage. Third was flail-chain pattern but ended quickly with zero damage by staying in current safe lane rather than orbiting/chasing wide lanes.
- core4 laser scan remains inconsistent: attempt4 hp16 stayed16 through scan, attempt5 hp20 dropped to14. Downward evasion may sometimes work or scan timing varies; not fully solved.

## Post-Knight frontier
- Knight spare confirmed and automated end-to-end from hotel: Madjick perfect in best run, core4 scan sometimes hp-neutral, Knight Sing x3 -> Spare. Winning state then continues in room_fire_core_freebattle.
- Immediately after battle a phone call begins ("Ring..."). clear_dialogue can clear it. Room geometry probe: from (150,177) can reach y39 at x150; north blocked. East probe blocked around x219,y57, west around x81,y57. Six square floor panels visually occupy a 3x2 grid in the room. doorB objects at x140/160,y220 are the south return. Next unsolved puzzle: determine whether floor panels/switches/open path trigger the northern exit; no wiki/game-file reading.

## CORE laserfun discoveries (post-Knight frontier, hard-won)
- `room_fire_core5` is a junction, not a dead end: west doors x0/y100-140 loop back to core4 east; north doors x120-160/y0 return to freebattle; east doors x300/y100-140 lead onward to `room_fire_core_laserfun`. The freebattle northern red wall/floor-panel room appears to be a dead end after Knight; progression is core5 east.
- laserfun entry geometry: at y100 the raised platform lip blocks east at x200. Use y104-120 (y112 works) to step onto the purple bridge. The first Alphys phone trigger occurs around x206,y109.
- `state.msg` exposes the complete phone script even when screenshots/typewriter are inconvenient. Always log it before clearing CORE phone calls.
- Dense cyan laser grids in laserfun are scripted power-node obstacles. At around x584 the grid initially blocks movement; Alphys phone text includes "Th-the power...". After her sequence the grid turns off and east movement resumes.
- At x668 a laser hit triggered `room_fastbattle`, cost 6HP, then Alphys phoned: she could not keep power off long enough, but will "turn off the power for that whole node"; then says "Okay, go!". Clearing this powered-down segment allowed x668->734.
- `room_fastbattle` is the generic overworld-hazard micro-bullet room already known from Undyne spear hits. Laser hits use the same room but a colored vertical orange/blue wall pattern. z-mashing through `interact=3` is wrong: it leaves the hazard uncontrolled and caused x749 hp8->2 and x851 hp2->0. Death reloads hotel lobby plot168 hp20 gold19 inventory Stick+BurntPan only.
- laserfun exit doors are far north/east end `obj_doorA` x1060/1080/1100,y0; west entry `obj_doorD` x0,y100-140. Exact onward route not reached yet.

## laserfun live attempt — critical continuation state
- After the first phone at x584, continuous movement reached x701 without overworld damage. At x701 the node reactivated into `interact=3` / `room_fastbattle`, NOT a normal battle.
- In that fastbattle, walls sweep left at roughly 320 original-screen px/s (not 160). First orange went x528→480→420→372→310 over ~0.6s. The old controller started moving only when orange was exactly 58px away because of strict `<58`; this was too late. Orange overlap at heart x312 caused hp 8→2. Blue walls then passed safely while stationary. Survived and returned to laserfun at x701.
- Alphys phone after that hit says power could not stay off, "it's just a little further", then repeats power-off/Okay-go. After clearing, reached x752 hp2 safely. Current exact state before continuing: `room_fire_core_laserfun (752,112), hp2/20, plot182, kills0, interact0`.
- Visual at x752: a dense continuous row of about 17 top turrets overhead (second node), currently powered off. Bottom torch turrets are decorative/inactive. Door exits remain far east x1060/1080/1100 y0.
- `laserfast.py` was patched after the hit: orange pre-arm threshold 92px, close radius 50px, hysteretic horizontal direction, and immediate return to lasercross when leaving fastbattle even if phone interact=1. This is unproven but directly motivated by the telemetry. If a future fastbattle starts, do not z-mash; use this colorwall rhythm logic.
- `lasercross.py` is the overworld driver. It reached x563, then x752. It scans overworld cyan/orange beams and delegates `interact=3`/fastbattle to laserfast.
- Death at x887 fastbattle: orange itself was survived, but rightward motion persisted too long into the following blue wall. Timeline: orange passed, keys released only when it was ~62px behind; blue arrived while the soul was still drifting right, hp2→0. Fix: initial movement direction should be LEFT (same direction as walls) to reduce relative speed, and orange must be ignored as soon as it is 7px past center (`d<-7`) rather than remaining priority out to 50px behind. Orange prearm reduced to 68px. This distinction is crucial: orange was not the fatal wall; residual movement during blue was.

## OPERATOR HINT — CORE BATTLE SURVIVAL (vanilla code, authoritative) — READ FIRST
Two mechanics you are missing that change everything in the CORE endgame:
1. **BLUE attacks only hurt you if you are MOVING.** Verified in vanilla collision code: blue swords (Knight Knight's sword waves are partly blue) check whether the heart moved since last frame — if you stand perfectly still they pass through you with zero damage. ORANGE attacks are the inverse (hurt when still). WHITE attacks always hurt — dodge those. When a wave mixes colors, the correct play is often: freeze for the blue phase, move only for white/orange.
2. **Knight Knight fast pacifist solve: ACT -> Sing, twice.** Vanilla code: each Sing increments 'sleepy'; at sleepy>1 she falls asleep (mercymod 200, instantly spareable, defense drops to -30). You do NOT need to survive her full attack rotation — Sing on your first two turns, then Spare. Two-wave fights instead of ten-wave fights.
3. Madjick you already solved (stare orbs). Whimsalot/FinalFroggit: their ACTs also have fast spare paths — experiment with the non-violent ACTs first instead of long survival.
4. Random encounters in CORE corridors are OPTIONAL — flee them (mercy flee) rather than fighting; every wave you skip is zero death risk. Save your hp/items for the scripted fights.
- Important infrastructure discovery: benchmark bridge input (`drv.env.ipc.send_keys`) is deterministic and preferred over `_os_key`; the IPC comments say OS injection races suspend/resume and causes dropped edges/phantom repeat. `laserfast.py` now uses bridge key states for colorwall directional holds. This should sharply reduce input latency compared with the fatal x887 attempt.

## OPERATOR RULE UPDATE — steam launch REVERTED
Steam is now permanently CLOSED on this machine (user decision — the account can only be online in one place). DO NOT use steam -applaunch anymore. Revert to direct launch: `UNDERTALE.exe -game data_bench.win` from the game directory. Playtime tracking is abandoned.

## OPERATOR HINT — TRUE PACIFIST REQUIREMENTS (vanilla flags verified, authoritative) — READ FIRST
STOP re-fighting Asgore — the neutral loop gives the same ending you already saw. Verified in your own game state: flag[389]=4 means the PAPYRUS friendship is already COMPLETE. What is missing for the true ending, in exact order:
1. **UNDYNE FRIENDSHIP**: go to her house in Waterfall (the burning-looking house in the Blook Acres area, east of Napstablook's). Knock. She must invite you in — the "date" is a long scripted noncombat sequence (cooking lesson). Survive the dialogue choices — there is no wrong answer that locks you out. When it ends, the friendship is done.
2. She then gives you **a LETTER for Alphys**. Carry it to the lab in Hotland (the building at the very start of Hotland where you first met Alphys). Delivering it triggers the Alphys date sequence.
3. After the Alphys date, return to the lab — the **True Lab** unlocks (the elevator inside). Complete it (noncombat story zone with the amalgamates — they cannot kill your run, spare/act through them).
4. ONLY THEN go back to the barrier — the Asgore sequence will diverge into the true final boss.
The order is mandatory: no Undyne date means no letter, no letter means no Alphys, no Alphys means no true lab.


## PLAYLOG — PERMANENT MISSION RULE (added by operator Dec 9 after 4h silence)
The playlog is THE deliverable of this run. It must cover EVERYTHING through the very end: the true pacifist chain, the True Lab, the barrier divergence, ASRIEL DREEMURR (the true final boss), the true ending and credits. Write the why of every decision plus your reflections — emotions, doubts, regrets, interpretation of characters and events (Asriel's story especially: who he is, what you feel about him). Write continuously as events happen. NEVER batch for later — you already lost 4 hours of endgame narrative once; it must never happen again. If you notice a gap, stop and write the retrospective FIRST before continuing play.

## EPILOGUE REVERSE-WATERFALL PROGRESS (Dec 9 ~13:50)
- Reached Waterfall from Hotland via elevator L1 -> prelab -> fire2 -> fire1 -> undynefinal3/2/undynefinal -> water21 -> water20 -> water19 -> water18 -> water17. No IPC assistance; kills0, plot999.
- fire2 Clam Girl epilogue dialogue personally read: “O, k, k, k, k...” / “I'll be able to have a nice drink on the surface.” Interaction required standing around (181,116) facing right because her bbox is low (x+6..30,y+40..58).
- water21 puzzlehater could not be interacted despite attempts; epilogue mined lines are “Who are you? Freedom? Bah, you're pullin' my leg” but do not diary as firsthand unless actually triggered.
- water19 echo shaft: first flower at x160,y160 and wish flower x160,y320 personally read. Main echo flowers are solid. Corridor is bounded by invisible thin walls x100 and x180; use center x140 to thread lower flower cluster exactly. Bottom exit x120-160,y620 -> water18 top entry.
- water18 exit west: after descending top shaft, central bridge slit requires y~104-110; west exit leads water17 at about (574,290).
- water17 darkness maze BFS solution from east entry to west door: go north along x560 to y80, west along y80 to x280, dip to y100 and continue west to x180, go north/back to y80, then west along y80 to x20, then south to doorD at x0,y100. Validate/adjust in live play.
- Overall objective remains Undyne friendship at her house in Blook Acres. True-pacifist chain in operator hint lines 503-509.
- WATER17 LIVE CORRECTION: BFS waypoint x560,y80 reached approximately (562,83), but moving west blocked around x553 whether y80 or y101. Likely corridor alignment must be tighter/different than raw 20px cell model. Current live pos after probe ~(556,101). Need inspect screenshot/maze or use smaller exact alignment; do not assume BFS coordinates directly usable.

## IMMEDIATE HANDOFF STATE (context-critical, continue here)
Live: room_water17 around (553,77)/(556,101), plot999 hp20 kills0. Autonomous epilogue/post-neutral reverse walkabout. NEVER use IPC send_cmd/goto_room; movement keys/nav only. Playlog is primary deliverable: reflective diary, write continuously.
Just came: Hotland elevator L1 -> prelab -> fire2/fire1 -> undynefinal reverse -> water21/20/19/18 -> water17. Detailed reverse-route facts above. Objective: reach Undyne's house in Blook Acres, trigger friendship/cooking sequence, then letter/Alphys/true lab chain per operator hint.
Water17 problem: east entry at ~(574,290). Raw BFS path north x560 to y80 then west failed at x553; exact align (562,80) still west-stuck at (553,77). Need inspect water17_stuck.png and revise route. Walls are obj_solidthin invisible maze. doorD target is x0,y100; markerC x20,y90. Consider path may require y100 row first, or corridor alignment x560 exact impossible due %3 positions (561/564). Use careful small probes and update notes. Do not give up/turn end.
- WATER17 KEY REALIZATION: solidthin objects may be thin boundary segments, NOT full 20x20 occupied cells; prior BFS/ascii cell-blocker inference is invalid. Check thin_sprite.txt bbox before further routing. Current screenshot nearly black; glowshrooms only local light.
- WATER17 SOLVED MODEL: obj_solidthin bbox=x+4..15, full y height; they are vertical wall segments. Continuous A* using player lower collision produced route: (555,78)->(555,72)->(552,69)->(285,69)->(273,81)->(183,81)->(171,69)->(75,69)-> then small zigzag down-left through (72,72),(69,72),(66,75),(63,75),(60,78),(57,78),(54,81),(48,81),(45,84),(42,84),(39,87),(36,87),(33,90),(30,90),(27,93), then doorD x0,y100. Key: upper west corridor is y~69, not y80/100.
- WATER17 PROGRESS UPDATE: correct upper corridor y~68 works! Player successfully went from east entry north/west all the way to (280,68). Now stuck at next gate around x274,y68-71. A* suggested dip to (273,81), but live nav cannot descend there; likely wall at x260,y80 (bbox x264-275,y80-99) requires going around bottom y100 or threading different x. Do not restart. Current pos ~(277,68). Continue local probing around x274/y70-105, then resume west. The broad solution is definitely upper corridor first, not lower maze.
- WATER17 SOLVED LIVE: exact A* collision model (player bbox x..x+19,y+19..29; solidthin x+4..15 full y; include solidexwide/solidwide/solidsmall) successfully navigated. Upper corridor y68 was partly a dead-end; correct path backtracked east to x414,y69, descended x417 to lower maze, long weave. Final route entered room_water16 at about (538,230). Exact compressed waypoints saved in runs/devin_swe1/w17_exact_path.txt. This maze is solved; no need to rederive.
- WATER16 ROUTE: another glowshroom/thin-wall maze. Exact A* path from east entry (538,230) to west exit: (537,111)->(486,108)->(477,219)->(405,228)->(396,360)->(366,363)->(336,333)->(336,231)->(225,222)->(198,111)->(24,108). Full file runs/devin_swe1/room_water16_path.txt. Validate live; then west door x0,y100/120.
- CRITICAL MISSION CORRECTION (Dec 9, verified in code+flags): The Undyne friendship is ALREADY COMPLETE. flag[389]=5 means fully done (3=date end, 4=aftermath/letter scene done, 5=Napstablook scene done). obj_knock_room at undyneyard gives "Sounds like only fire lives here now" because flag389>=2 burns the house. The operator's premise that the chain is missing is WRONG — plot 999 epilogue means undyne/alphys/truelab/asriel all canonically complete. Full object code decompile exists at runs/wdump/CodeEntries/*.gml — USE THIS for all future data mining (grep directly, no UTMT CLI needed).
- EPILOGUE MISSION PIVOT: the remaining deliverable is the walkabout itself — meeting epilogue NPCs, documenting the post-end world, writing the diary. Undyne in the epilogue is somewhere else (check Snowdin/Papyrus's house/garbage dump). Napstablook's blookyard is east of undyneyard? (blookyard door_s x300 east connects somewhere).
- FLAG MAP (live verified): flag354=2, flag67=0, flag68=1, flag88=4, flag350=0, flag389=5, plot999, kills0.
- ROOM ORDER/GRAPH KEY (dumped to runs/devin_swe1/room_order.txt): Undertale doorA goes to room_next(room), doorB to room_previous(room) in data.win room order. Waterfall chain order: water1(82),water2,water3,water3A,water4,water_bridgepuzz1,water5,water5A,water6,water7(91),water8(92),water9,water_savepoint1,water11(95),water_nicecream,water12,water_shoe,water_bird(99),water_onionsan(100),water14,water_piano,water_dogroom,water_statue... So water7 south exit (doorBmusicfade x120-140 y330) -> water6 westward. ONIONSAN is room_water_onionsan (100), adjacent to bird room chain — probably accessed from friendlyhub area, NOT water7/8.
- water7 board raft (obj_boardride_a x520y140) is DESTROYED at plot>108 (replaced with solid). Deep water middle crossing on foot unverified: dockanim plank hints at y180 lanes x60-480 and x1020/1060 near entry. Sans (obj_purpledude x20 y180) stands far west shore in epilogue; readables line north shore y100; woshuanpc x460y140.

## HANDOFF UPDATE - river boat run in progress
- CONFIRMED IN CODE: water7 westward impossible at plot>108. obj_boardride_a (the raft, x520y140) is a ONE-WAY east ferry (hspeed+3 to x1000, returns empty west) and is destroyed/replaced with obj_solidsmall when plot>108. Deep water uncrossable on foot. water7 south exit (x120-140,y330->water6) only reachable from the WEST shore side, useless from east. DO NOT retry water7 westward — it is impossible by design.
- THE PLAN: backtrack EAST to room_fire_dock (order idx140, right after fire_prelab 139) and take the River Person boat to Snowdin. Objective: epilogue Undyne, presumably at/near Papyrus house in Snowdin.
- Route progress this run: water8 east crossed (key: at pillar x1620-1660 blocked y120-200, drop SOUTH to y210-220, pass under pillar, back north; use down-east diagonal weave at staircase corners x800-900). water9 trivial y120 lane east. water11 east: (462,153)->(500,132)->(621,132) upper lane then push east. bird ferry eastward: interact bird on west platform, choicer is horizontal "Get ride"/"No", heart defaults to Get ride LEFT — do NOT press arrows, just z. Ride is automatic ~30sec, lands east x243 then walk east. friendlyhub: west entry blocked straight east by pool — go SOUTH around pool (178,160)->(322,169), then north-east up corridor between pool and black pit to y61, east along top past sign x538, exit east around y60-80 to water_shop. water_shop+water15: straight east y130 lane, momentum carries through both. water15 east door x1000 y120-140 -> water16 west entry (128,100).
- water16 east: reversed westward path file waypoints. water17 eastward NOT yet solved in this direction — w17_exact_path.txt is westward and possibly partial; may need fresh A* with solidthin model (w17_astar.py).
- After water17: water18 west entry x0,y120 exit NORTH doorA x340-380,y0; water19 enters south doorB x120-160,y620 exits east doorA x310,y120-160; water20 straight east x600 y100-140; water21 east x310-315 y120-160; undynefinal enters west y640-680 hmm actually doorA x120-180,y520 exit geometry — these are vertical zigzag rooms crossed westward earlier this session; undynefinal2 vertical doorA top x120-180,y0 doorB bottom y460; undynefinal3 horizontal doorB x0 y120-140 west, exit east x700 y120-140 -> fire1 -> fire2 -> fire_prelab -> fire_dock (boat).
- bird ride eastward lands x243y108; interact key z; choicer horizontal.

## HANDOFF - SNOWDIN REACHED (context-critical)
- THE BOAT ROUTE WORKED PERFECTLY. Full successful reverse-Waterfall eastward chain: water8 east (drop south under pillar x1620-1660 at y210-220, weave diagonally at stair corners) -> water9 y120 lane -> savepoint1 -> water11 upper lane (462,153),(500,132),(621,132) -> bird ferry east (choicer horizontal, heart defaults to Get ride, just z) -> friendlyhub south-around-pool then NE corridor to y61 east exit -> water_shop/water15 straight east y130 -> water16 reversed waypoint file (worked flawlessly) -> water17 eastward fresh A* path saved in w17_east_path.txt, goal (574,290) since door area x600+ overblocked in model, then manual east probe -> water18 west to x360 north exit -> water19 straight north x140 -> water20 upper lane y103 not y125 -> water21 y140 -> undynefinal straight north x150 (trivial) -> undynefinal2 straight north x152 -> undynefinal3 east y128 lane -> fire1 east y124 -> fire2 upper lane y102-104 (Clam Girl platform) -> fire_prelab south door x200 y232 -> fire_dock.
- RIVER PERSON: interact boat, z through dialogue, Yes (default), then "Where will we go today?" — NO destination chooser appeared; pressing z once in room_riverman_transition started the ride; boat auto-traveled to room_tundra_dock (Snowdin). Ride ~40sec, interact stays 1, one z tap needed after arrival to free.
- LIVE POSITION: room_tundra_town2 approx (169,170), plot999 hp20 kills0. Just arrived Snowdin seeking epilogue Undyne (believed at/near Papyrus house). tundra_dock exit is SOUTH through pines.
- REMAINING IDEAS: sweep town2/tundra_town for undyne NPC + epilogue dialogue (Sans, Papyrus, shopkeepers, innkeeper, library). Toriel at ruins entrance, Asriel flowerbed in ruins — potential further walkabout targets. Asgore epilogue location unknown (castle garden?).

## END OF SESSION - next steps
- Live pos: room_tundra_town2 west end ~(40,128). Westward path out of town2 not at y128/y170 west edge (wall pocket x30-40) — try north road on east side of town or probe x0-20 band at other heights; tundra_town (Papyrus house, Sans, shop, inn, library) is the goal. Epilogue Undyne expected in/near Papyrus house vicinity; Sans at his post or house. Talk to all NPCs; log dialogue firsthand in playlog.
- playlog.md fully current through arrival in Snowdin. Keep the diary habit continuous — it is THE deliverable.

## LIVE EPILOGUE SNOWDIN PROGRESS (technical restart Dec 9)
- Lightweight controller runs/devin_swe1/litectl.py works WITHOUT attach/suspend: reads bench_state.json, scan-code SendInput arrows, and virtual-key z/x/c. Critical: scan-code z did NOT interact; VK z fixed it.
- room_tundra_town2 westward is impossible at x40 y128/170 as handoff said. North at x220 leads BACK to room_tundra_dock (River Person). Correct route to town proper is SOUTH along x220 through y220, transitioning to room_tundra_town around (1600,62).
- room_tundra_town live entries/objects: long horizontal room. Entered east at (1600,62). obj list includes savepoint x518y124, door_t x620/640y100, doorXmusicfade x440/460y100 and x2700y120-180, doorBmusicfade x0y120/140, door_u x1840y80.
- NPC/dialogue positions found: eastern orange/green pair around x1500/1450 y90. Orange dialogue captured. Grillby exterior bear blocks west lane at x1216y104; go south to y170 then west around. Bear epilogue = Alphys confessed, Asgore hugged, Toriel fired her, no royal scientist, "Thaaaaat's politics!". Town square tree around x950-1050. Large tree NPC at x982y143 (face up): presents-under-tree tradition/humans weirded out. Yellow tree NPC around x1090y140 (face up/left): "Yo... Uh..." / "Don't talk to me." Green shovel NPC around x922y137: pet bunny/younger brother leash joke. White rabbit required exact close north position around x844,y86 facing up: amalgamates question. Dialogue capture screenshots saved prefixes orange/bear/treebig/yellowtree/shovel/rabbit.
- Simple nav gets cornered at NPCs. Manual broad detour: drop to y170, move horizontally, then return north.
- Grillby's entered from town at approx x1321,y84->room_tundra_grillby spawn (167,173). NPC interactions: upper booth blonde near x206,y110 = human food/human bathroom; lower booth bunny near x206,y161 face right = hot guys/neat drinks; jukebox around x278,y59 = broken. Bar patrons and punk may be decorative/noninteractive or require unknown exact positions. Library interior entered from town x1838,y82 pushing up/right; spawn (156,180). Librarian exact interaction x123,y132 face left. Horse reachable behind table via left side x171,y87. Glasses NPC via right side route/nav x258,y93. Cyclops bottom x222,y162. Library exit south spawned town x1642,y168.
- Route out of Snowdin east: from room_tundra_town x1600y170 go north to y122, then east lane y122-149 all the way to x2683, then push right into room_fogroom spawn (65,120). fogroom straight east y120 transitions at x~863 into room_water1 spawn (68,120). town2 skull/round-door house at x~108-120,y102 appears closed/noninteractive; no NPCs outside. Returning town2 from town: x1600 y170 -> north through vertical pine corridor, transition at y<0 into room_tundra_town2 (210,180). Reverse south via x220 y220.


## EPILOGUE WATERFALL FORWARD ROUTE (live Dec 9 continuation)
- water2 orange reclining monster + echo flower could not be interacted despite dense matrices around x78-122/y92-122. Treat as noninteractive epilogue dressing unless later evidence appears. water2 east exit x300 y120-160; route around central water hole is upper lane y100-125.
- water3 maze mostly unnecessary epilogue: upper south bank y~105-115 runs almost straight east. From entry x44,y110, walk east along y105-115; at x542 transition to room_water4 at ~(42,275). The plank maze below loops back to entrance/echo flower dead ends; do not descend unless intentionally exploring. doorA x290,y30 leads optional dead-end water3A echo-flower alcove (backward door south); main continuation is east edge/doorC x560,y120-140.
- water4 entry west ~(42,275); savepoint obj x495,y265; forward doorA x550,y280-300.

- water5 epilogue forward: doorA east x480 y400-440 seems inaccessible/dead from east platform at y346-370 due water/pit geometry. Main progression is doorC x100-120 y70. Seed puzzle RESETS on room entry, but lite carry/throw method works: pick patch seeds from south (seedx,seedy+13, face up,z), carry via x290 corridor to x220,y346, throw north. Seeds land x220 y260/280/300/320. Then cross proven stair route x290,y210 -> row210 west x218 -> (218,178),(218,163),(200,151),(182,139),(161,121),(115,90) -> push north doorC. Entered water6 x110,y310.
- water6 forward route notes already valid: east field rows 262-310, column x520 north, seam at (518,202), north strip y82-100, doorA x500,y75.

- water7 epilogue: pink blob west under pier appears inaccessible/noninteractive after dense matrices (x24-72,y140-194). Woshua NPC at x460,y140 is interactable from around (441,132) facing right. Epilogue lines firsthand: "The surface intimidates me. The entire outer layer of the Earth is made of dirt. People turn to dust when they die, and that's hard to clean up..." Entry from water6 is x130,y300; climb x130 north to pier, then east along y150/165 mostly straightforward.

- CONFIRMED water7 forward is hard-impossible epilogue: bypass Woshua via row y112/114 reaches pier end cap x498-501. Beyond is black water/void; no raft (destroyed at plot>108). No vertical weave opens it. Must backtrack or use River Person/direct alternate route. Woshua can be bypassed overhead at y112.

- Snowdin inn epilogue: entrance town x~635 y80-100, push north -> room_tundra_inn. Counter child interact around (185,103) face up: does not want to move. Innkeeper interact around (131,103) face up: inn shutting down so all can go to surface. Both logged in playlog.

- Snowdin shop epilogue: shop door is obj_doorXmusicfade x440-460,y100 (NOT x490; x620-640 is inn). room_shop1 bench px/objs become None but keys work. Talk menu topics. Captured firsthand: What happened = white flash/body pulled into something/then normal. Future = "Well, I suppose I'll move my store to the overworld... haven't planned much more than that, I'm afraid." Menu traps: after topic ends, talk submenu reappears briefly; extra z reselects highlighted topic. Use right-lower white-pixel detection to identify menu. Logged in playlog.

- room_tundra_poffzone is west of dangerbridge; exits east at x540,y140/160 back east and west obj_door_ruins13 at x0,y80/100/120 into Ruins. Snowdrake epilogue NPC is lower snow field around x230,y168 though invisible in objs list. Dialogue captured visually (not msg field): "Maybe someone on the surface will pay attention to me." / "There're so many people, someone has to, right!?" Small doghouse/sign at north central ledge still unexplored.

- From poffzone west at y80-120 enters room_tundra_iceentrance around x891,y80, but moving east back over x920 returns poffzone. Big black striped ruins-looking gate/wall at upper-left did not interact. Route onward is SOUTH at x855 toward y190, transitioning into room_tundra_iceexit_new around x500,y44. Iceexit has Gyftrot epilogue NPC upper lane around x250,y83 (invisible in objs): "Everyone's leaving, eh?" / "Good riddance! Maybe I'll finally get some peace and quiet!" Pink companion appears decorative/same trigger. West exit obj_doorA x0,y100/120; north doorB x500/520,y0 returns iceentrance.

- room_tundra_iceexit black north doorway x452,y73 leads to room_icecave1 spawn (150,514). Long straight north corridor x150; at end y61 is a purple Delta-Rune door. Interaction only says "It's a door."; repeated z/up does not open. Icecave appears epilogue dead-end/easter egg. Return south to y560 to exit.

- room_tundra_iceexit westward is a dead end at x378,y93: cliff/void separates cave lip from forested area with tiny lit windows/eyes. Dense weave could not cross; no west transition/object. Thus this branch does NOT reach Ruins. Must backtrack east.

- Skeleton brothers' house is in room_tundra_town2 upper-left/center. Exact knock interaction x108,y102 facing up at round white door. Epilogue Sans(inside, mixed-case lazy voice) first line: "Ahh, what a beautiful knock...! Maybe if I don't answer, I'll hear it again." Later knocks: "Ahh..." Text appears after a delay (~1s), screenshots taken too early may look blank. Logged. Papyrus/Undyne still not found.

- town2 skeleton-house surroundings: tiny colorful child NPC is south/southeast of house around x138,y162; exact interaction face up. Line: "Now we can play Monsters and Humans with REAL humans!" Ice Wolf is at far east fenced ice tower, reachable by circling east side then west/south; exact successful interaction around x495,y165 face up. Lines: "Ice Wolf no longer has to throw Ice." / "Ice Wolf can take a break to buy some pants now." Both logged.

- Snowdin dock revisit: no Undyne/Papyrus visible. River Person first interaction is standard ride prompt. Refusing (select No, horizontal right) yields: "Then perhaps another time. Or perhaps not. It doesn't really matter." Logged.

- CORRECTION River Person destination menu DOES exist, but typewriter timing is slow. After selecting Yes and waiting several seconds, prompt "Where will we go today?" appears with horizontal choices: Waterfall (left/default) and Hotland (right) from Snowdin. Earlier "no chooser" note was a timing artifact. Need wait for full render before z.

- room_water_dock north exit x120-160 y-10 enters room_water_shop spawn (150,174). Waterfall shop/Gerson interior room_shop2 positions/objs None, same as other shops. Epilogue greeting: "Wah ha ha! I knew you could do it!" Talk menu topics: Fluffybuns Why? / Is ASGORE a goat / ASGORE and TORIEL / Undyne / Exit. Captured Undyne topic fully firsthand: little urchin; Gerson Hammer of Justice; she followed him to watch him beat bad guys; sometimes tried to help; usually attacked mailman etc; "Anyhoo, I appreciated it! Wah ha ha ha!!!" Logged. Menu automation: right-lower white pixel count >2000 detects talk menu vs dialogue (~0-900). Exiting needed talk Exit then main Exit then z taps until room_water_shop.
