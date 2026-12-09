import json, os, subprocess, time, datetime

STATE = r'C:/Users/Administrator/AppData/Local/UNDERTALE/bench_state.json'
LOGD = r'C:/Users/Administrator/repos/undertale-bench/runs/devin_swe1'
DEVIN = r'C:\Users\Administrator\AppData\Local\devin\cli\bin\devin.exe'
REPO = r'C:\Users\Administrator\repos\undertale-bench'

def log(msg):
    line = datetime.datetime.now().strftime('%H:%M') + ' ' + msg
    with open(os.path.join(LOGD, 'watchlog.txt'), 'a', encoding='utf8') as f:
        f.write(line + '\n')
    print(line, flush=True)

def devin_count():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq devin.exe'], capture_output=True, text=True).stdout
        return out.count('devin.exe')
    except Exception:
        return -1

def read_state():
    try:
        with open(STATE) as f:
            d = json.load(f)
        return d
    except Exception:
        return None

RESUME = """TECHNICAL RESTART: your CLI session ended (not a death in-game). Everything you need is in runs/devin_swe1/notes.md — read it fully first, then continue exactly where you were. The game is still running and untouched. ABSOLUTE RULE: never end your turn for any reason — no summaries, no stopping points, no handoff messages; when a subtask finishes you continue in the same turn. No wiki/walkthrough/game-file reading. playlog.md whys, notes.md memory. Continue playing toward Snowdin town and beyond."""

last_key = None
last_change = time.time()
dead_since = None
n = 10
while len(os.listdir(LOGD)) < 9000:
    time.sleep(60)
    d = read_state()
    dc = devin_count()
    if d:
        key = (d.get('room'), d.get('plot'))
        if key != last_key:
            log(f"STATE room={d.get('room')} plot={d.get('plot')} hp={d.get('hp')} gold={d.get('gold')}")
            last_key = key
            last_change = time.time()
        stall_min = (time.time() - last_change) / 60
        if stall_min > 40 and int(stall_min) % 20 < 1:
            log(f"STALL? same room/plot for {int(stall_min)}min room={d.get('room')} plot={d.get('plot')}")
    if dc == 0:
        if dead_since is None:
            dead_since = time.time()
            log('CLI dead — waiting before restart')
        elif time.time() - dead_since > 180:
            n += 1
            outf = os.path.join(LOGD, f'cli_output{n}.log')
            try:
                subprocess.Popen([DEVIN, '--model', 'swe-2-1', '--permission-mode', 'dangerous', '-p', '-c', '--', RESUME],
                                 stdout=open(outf, 'w'), stderr=subprocess.STDOUT, cwd=REPO,
                                 creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS)
                log(f'CLI relaunched -> cli_output{n}.log')
            except Exception as e:
                log(f'relaunch failed: {e}')
            dead_since = None
    else:
        dead_since = None
