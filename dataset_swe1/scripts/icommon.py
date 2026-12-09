"""Interactive common harness - importable, keeps env in a module-level singleton."""
import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
import win32gui
import undertale_bench.suspend as susp
import win32process
import numpy as np
from undertale_bench import UndertaleEnv

env=None;obs=None;pid=None
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
def connect():
    global env,obs,pid
    found=[]
    win32gui.EnumWindows(cb,found)
    _,pid=win32process.GetWindowThreadProcessId(found[0])
    for i in range(12):
        try:susp.resume(pid)
        except Exception:pass
    time.sleep(1.5)
    env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=2,battle_step_frames=2)
    env._attach()
    st=env.ipc.wait_state(timeout=20)
    try:susp.suspend(pid)
    except Exception:pass
    env._paused=True
    try:win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
    except Exception:pass
    obs=env._obs(st)
    return obs
def step(keys,n):
    global obs
    obs=env.step({'keys':keys,'hold_frames':n})[0]
    return obs
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def fg():
    try:
        found=[]
        win32gui.EnumWindows(cb,found)
        win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
    except Exception:pass
def settle(maxpoll=60):
    pm=None;stable=0
    for j in range(maxpoll):
        step({},3)
        p=pos()
        if room()!='room_tundra_iceentrance':return p,'leave'
        if p==pm:
            stable+=1
            if stable>=2:return p,'rest'
        else:stable=0
        pm=p
    return pos(),'timeout'
def slide(d,pre=10):
    p0=pos()
    step({d:True},pre)
    end,stt=settle()
    return p0,end,stt
def scrshot(name):
    from stepper import save
    fg()
    for i in range(4):step({},2)
    save(obs,name)
    return obs
def scan():
    import tscan2
    fg()
    for i in range(4):step({},2)
    scr=np.array(obs['screen'])
    s,cam,nm,res=tscan2.scan_report(scr,*pos())
    return s,res,nm
