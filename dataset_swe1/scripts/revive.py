"""Brute-force revive the game to free-running. Safe to run anytime."""
import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
import undertale_bench.suspend as susp
import win32gui,win32process
from pathlib import Path
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
found=[]
win32gui.EnumWindows(cb,found)
_,pid=win32process.GetWindowThreadProcessId(found[0])
sf=Path(os.environ['LOCALAPPDATA'])/'UNDERTALE'/'bench_state.json'
mt0=sf.stat().st_mtime
for rnd in range(10):
    for i in range(30):
        try:susp.resume(pid)
        except Exception:pass
    time.sleep(1.0)
    if sf.stat().st_mtime>mt0:
        print('ALIVE',flush=True)
        sys.exit(0)
print('STILL FROZEN',flush=True)
sys.exit(1)
