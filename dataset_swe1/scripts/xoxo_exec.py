"""Self-healing XOXO executor. Robust stepping: fast timeouts + auto revive/reconnect on stalls.
Everything flows through this one script. Logs to xoxo_exec.log."""
import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
LOG=open('runs/devin_swe1/xoxo_exec.log','w',buffering=1)
def log(*a):print(*a,file=LOG,flush=True)
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
import win32gui
import stepper
import tscan2

env=None;obs=None
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
def game_hwnd():
    found=[]
    win32gui.EnumWindows(cb,found)
    return found[0] if found else 0
def revive(pid):
    from pathlib import Path
    sf=Path(os.environ['LOCALAPPDATA'])/'UNDERTALE'/'bench_state.json'
    mt0=sf.stat().st_mtime if sf.exists() else 0
    for rnd in range(8):
        for i in range(30):
            try:_susp.resume(pid)
            except Exception:pass
        time.sleep(0.8)
        try:
            if sf.stat().st_mtime>mt0:return True
        except Exception:pass
    return False
def connect():
    global env,obs
    e=UndertaleEnv(mode='lite',obs_screen=True,step_frames=2,battle_step_frames=2)
    e._attach()
    e.ipc.timeout=6.0
    for _ in range(30):
        try:_susp.resume(e._pid)
        except Exception:pass
    try:_susp.suspend(e._pid)
    except Exception:pass
    e._paused=True
    st=e.ipc.wait_state(timeout=10)
    env=e
    obs=env._obs(st)
    try:win32gui.SetWindowPos(game_hwnd(),-1,0,0,0,0,0x3)
    except Exception:pass
    return obs
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def stt():return obs['state']
def step(keys,n):
    """self-healing step: on timeout, revive + reconnect + retry once"""
    global obs,env
    try:
        obs=env.step({'keys':keys,'hold_frames':n})[0]
        return obs
    except Exception as ex:
        log('step stall, reviving:',repr(ex)[:80])
        try:revive(env._pid)
        except Exception:pass
        connect()
        obs=env.step({'keys':keys,'hold_frames':n})[0]
        return obs
def settle(maxpoll=40):
    pm=None;stable=0
    for j in range(maxpoll):
        step({},2)
        p=pos()
        if room()!='room_tundra_iceentrance':return p,'leave'
        if p==pm:
            stable+=1
            if stable>=2:return p,'rest'
        else:stable=0
        pm=p
    return pos(),'timeout'
def slide(d,hold=25):
    p0=pos()
    step({d:True},hold)
    end,st=settle()
    log(f'slide {d}: {p0}->{end} [{st}]')
    return end,st
def scan():
    try:win32gui.SetWindowPos(game_hwnd(),-1,0,0,0,0,0x3)
    except Exception:pass
    for i in range(3):step({},2)
    scr=np.array(obs['screen'])
    s,cam,nm,res=tscan2.scan_report(scr,*pos())
    return s,{tscan2.TNAME.get(k,k):v for k,v in sorted(res.items())}
def save(name):
    stepper.save(obs,name)

# ---------- main calibration + execution ----------
log('connecting')
connect()
log('connected',pos(),room(),'frame',stt()['frame'])
# measure east slide from entry row y112
s,res=scan()
log('baseline scan',s,res)
p0=pos()
step({'right':True},35)
track=[]
for i in range(25):
    step({},2)
    track.append(pos())
    if room()!='room_tundra_iceentrance':
        log('LEFT ROOM at',pos(),room())
        break
end,st=settle()
log('east35 from',p0,'end',end,st)
log('track',track)
s,res=scan()
log('post-scan',s,res,'pos',pos())
save('xe_aftereast35')
log('done phase1')
