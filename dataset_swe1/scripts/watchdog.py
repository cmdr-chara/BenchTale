import json, os, subprocess, time, datetime, glob, re
import msvcrt, sys
_lockf = open('C:/Users/Administrator/repos/undertale-bench/runs/devin_swe1/wd.lock', 'w')
try:
    msvcrt.locking(_lockf.fileno(), msvcrt.LK_NBLCK, 1)
except OSError:
    sys.exit(0)


STATE = r'C:/Users/Administrator/AppData/Local/UNDERTALE/bench_state.json'
LOGD = r'C:/Users/Administrator/repos/undertale-bench/runs/devin_swe1'
DEVIN = r'C:\Users\Administrator\AppData\Local\devin\cli\bin\devin.exe'
REPO = r'C:\Users\Administrator\repos\undertale-bench'

def log(msg):
    line = datetime.datetime.now().strftime('%m%d %H:%M') + ' ' + msg
    with open(os.path.join(LOGD, 'watchlog.txt'), 'a', encoding='utf8') as f:
        f.write(line + '\n')
    print(line, flush=True)

PS_CLI = "(Get-CimInstance Win32_Process -Filter \"Name='devin.exe'\" | Where-Object { $_.ExecutablePath -like '*Local*devin*cli*' -and $_.CommandLine -notlike '*serve-web*' -and $_.CommandLine -notlike '*watchdog*' })"

def cli_procs():
    try:
        out = subprocess.run(['powershell', '-Command',
            PS_CLI + " | Select-Object -ExpandProperty ProcessId"],
            capture_output=True, text=True, timeout=30).stdout
        return [int(x) for x in out.split() if x.strip().isdigit()]
    except Exception:
        return []

def devin_count():
    return len(cli_procs())

def kill_cli():
    for pid in cli_procs():
        try:
            subprocess.run(['taskkill', '/F', '/PID', str(pid)], capture_output=True, timeout=15)
        except Exception:
            pass

def next_n():
    mx = 0
    for f in glob.glob(os.path.join(LOGD, 'cli_output*.log')):
        m = re.search(r'cli_output(\d*)\.log', os.path.basename(f))
        if m:
            mx = max(mx, int(m.group(1) or '1'))
    return mx + 1

RESUME = """TECHNICAL RESTART: your CLI session ended (not a death in-game). Everything you need is in runs/devin_swe1/notes.md — read it fully first, then continue exactly where you were. The game is still running and untouched. ABSOLUTE RULE: never end your turn for any reason — no summaries, no stopping points, no handoff messages; when a subtask finishes you continue in the same turn. No wiki/walkthrough/game-file reading. playlog.md whys, notes.md memory. Continue playing toward Snowdin town and beyond."""

log('watchdog v2 online')
last_key = None
last_change = time.time()
dead_since = None
while True:
    time.sleep(60)
    try:
        try:
            with open(STATE) as f:
                d = json.load(f)
        except Exception:
            d = None
        if d:
            key = (d.get('room'), d.get('plot'))
            if key != last_key:
                log(f"STATE room={d.get('room')} plot={d.get('plot')} hp={d.get('hp')}")
                last_key = key
                last_change = time.time()
            stall = (time.time() - last_change) / 60
            if stall > 60 and int(stall) % 30 < 1:
                log(f"STALL room={d.get('room')} plot={d.get('plot')} for {int(stall)}min")
        dc = devin_count()
        if dc == 0:
            if dead_since is None:
                dead_since = time.time()
                log('CLI dead detected')
            elif time.time() - dead_since > 150:
                kill_cli()
                time.sleep(3)
                n = next_n()
                outf = os.path.join(LOGD, f'cli_output{n}.log')
                try:
                    subprocess.Popen([DEVIN, '--model', 'swe-2-1', '--permission-mode', 'dangerous', '-p', '--', RESUME],
                                     stdout=open(outf, 'w'), stderr=subprocess.STDOUT, cwd=REPO,
                                     creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS)
                    log(f'CLI relaunched -> cli_output{n}.log')
                except Exception as e:
                    log(f'relaunch fail: {e}')
                dead_since = None
        else:
            if dead_since is not None:
                dead_since = None
    except Exception as e:
        log(f'loop error: {e}')
