import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
LOG=open('runs/devin_swe1/probe4.log','w',buffering=1)
def log(*a):print(*a,file=LOG,flush=True)
t0=time.time()
import stepper
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
import numpy as np
import tscan2
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=2,battle_step_frames=2)
env._attach()
for _ in range(30):
    try:_susp.resume(env._pid)
    except Exception:pass
try:_susp.suspend(env._pid)
except Exception as e:pass
env._paused=True
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
log('connected',st['px'],st['py'],st['room_name'],round(time.time()-t0,1))
import win32gui
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
found=[]
win32gui.EnumWindows(cb,found)
try:win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
except Exception:pass
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def step(keys,n,tag=''):
    global obs
    obs=env.step({'keys':keys,'hold_frames':n})[0]
    log('step',tag,pos(),round(time.time()-t0,1))
    return obs
# measure east slide with long hold
log('start',pos())
step({'right':True},30,'east30')
track=[]
for i in range(20):
    step({},2,f'poll{i}')
    track.append(pos())
    if room()!='room_tundra_iceentrance':
        log('LEFT ROOM',pos(),room())
        break
log('track',track)
scr=np.array(obs['screen'])
s,cam,nm,res=tscan2.scan_report(scr,*pos())
log('scan:',s,{tscan2.TNAME.get(k,k):v for k,v in sorted(res.items())},'pos',pos())
stepper.save(obs,'p4_aftereast')
log('done')
