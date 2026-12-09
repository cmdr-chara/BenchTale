"""XOXO executor - exact probe3 connect template (proven 100%)."""
import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
LOG=open('runs/devin_swe1/xe.log','w',buffering=1)
def log(*a):print(*a,file=LOG,flush=True)
t0=time.time()
import stepper
import numpy as np
import tscan2
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
import win32gui
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=2,battle_step_frames=2)
env._attach()
for _ in range(8):
    try:_susp.resume(env._pid)
    except Exception:pass
try:_susp.suspend(env._pid)
except Exception:pass
env._paused=True
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
log('connected',st['px'],st['py'],st['room_name'],round(time.time()-t0,1))
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
found=[]
win32gui.EnumWindows(cb,found)
try:win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
except Exception:pass
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def step(keys,n):
    global obs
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
def scan():
    try:win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
    except Exception:pass
    for i in range(3):step({},2)
    scr=np.array(obs['screen'])
    s,cam,nm,res=tscan2.scan_report(scr,*pos())
    return s,{tscan2.TNAME.get(k,k):v for k,v in sorted(res.items())}
# PHASE 1: east slide measurement from entry row
s,res=scan()
log('baseline',s,res)
p0=pos()
step({'right':True},35)
track=[]
for i in range(25):
    step({},2)
    track.append(pos())
    if room()!='room_tundra_iceentrance':
        log('LEFT ROOM at',pos(),room())
        break
    if len(track)>3 and track[-1]==track[-2]==track[-3]:break
end,st2=settle()
log('east35 from',p0,'end',end,st2)
log('track',track)
s,res=scan()
log('post-scan',s,res,'pos',pos())
stepper.save(obs,'xe_aftereast35')
log('done')
