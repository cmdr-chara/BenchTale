import sys,os
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
LOG=open('runs/devin_swe1/probe2.log','w',buffering=1)
def log(*a):print(*a,file=LOG,flush=True)
import stepper
import numpy as np
import tscan2
env,obs=stepper.connect(step_frames=2,battle_step_frames=2)
import win32gui
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
found=[]
win32gui.EnumWindows(cb,found)
try:win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
except Exception:pass
def step(keys,n):
    global obs
    obs=env.step({'keys':keys,'hold_frames':n})[0]
    return obs
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
log('start',pos(),room())
# long east hold with per-frame tracking: hold 30 frames in one step, poll after
p0=pos()
step({'right':True},30)
# poll positions to trace the slide
track=[pos()]
for i in range(30):
    step({},2)
    track.append(pos())
    if room()!='room_tundra_iceentrance':
        log('LEFT ROOM',pos(),room())
        break
log('east30 track:',track)
# scan - did any tile flip?
scr=np.array(obs['screen'])
s,cam,nm,res=tscan2.scan_report(scr,*pos())
log('scan:',s,{tscan2.TNAME.get(k,k):v for k,v in sorted(res.items())},'pos',pos())
stepper.save(obs,'p2_aftereast')
log('done')
