import sys,os
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
LOG=open('runs/devin_swe1/probe1.log','w',buffering=1)
def log(*a):
    print(*a,file=LOG,flush=True)
    print(*a,flush=True)
log('starting')
import stepper
import numpy as np
import tscan2
log('connecting')
env,obs=stepper.connect(step_frames=2,battle_step_frames=2)
log('connected')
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
log('entry',pos(),room())
for i in range(4):step({},2)
log('post-step',pos())
stepper.save(obs,'p1_start')
scr=np.array(obs['screen'])
s,cam,nm,res=tscan2.scan_report(scr,*pos())
log('scan at entry:',s,'cam',cam,'nmarks',nm)
log('resolved:',{tscan2.TNAME.get(k,k):v for k,v in sorted(res.items())})
log('done')
