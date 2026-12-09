"""Full XOXO Hamiltonian path executor - real-time mode, scan-verified.
Path: K L B A C D E J I G H F then east exit.
Slides: E,E,N,W,S,E,E,S,W,N,E,N then E-exit."""
import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
LOG=open('runs/devin_swe1/xfull.log','w',buffering=1)
def log(*a):print(*a,file=LOG,flush=True)
t0=time.time()
import stepper
import numpy as np
import tscan2
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
import win32gui
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=2,battle_step_frames=2)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
log('connected',st['px'],st['py'],st['room_name'],round(time.time()-t0,1))
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
found=[]
win32gui.EnumWindows(cb,found)
HWND=found[0] if found else 0
try:win32gui.SetWindowPos(HWND,-1,0,0,0,0,0x3)
except Exception:pass
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def stt():return obs['state']
def step(keys,n):
    global obs
    obs=env.step({'keys':keys,'hold_frames':n})[0]
    return obs
def settle(maxpoll=50):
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
def scan(tag=''):
    try:win32gui.SetWindowPos(HWND,-1,0,0,0,0,0x3)
    except Exception:pass
    step({},2)
    scr=np.array(obs['screen'])
    s,cam,nm,res=tscan2.scan_report(scr,*pos())
    named={tscan2.TNAME.get(k,k):v for k,v in sorted(res.items())}
    log('scan',tag,s,named,'pos',pos())
    return s,named
def slide(d,hold=12):
    p0=pos()
    step({d:True},hold)
    end,st=settle()
    log(f'slide {d}: {p0}->{end} [{st}]',round(time.time()-t0,1))
    return end,st
def walk(keys,n,tag=''):
    step(keys,n)
    step({},2)
def walk_to_y(ty,tol=1,maxit=200):
    for i in range(maxit):
        x,y=pos()
        if abs(y-ty)<=tol:return True,pos()
        if room()!='room_tundra_iceentrance':return False,'leftroom'
        d='down' if y<ty else 'up'
        keys={d:True}
        if x>28:keys['left']=True
        step(keys,3)
        step({},2)
    return False,pos()
def exit_west(maxit=250):
    for i in range(maxit):
        if room()!='room_tundra_iceentrance':return True
        x,y=pos()
        keys={'left':True}
        if y<115:keys['down']=True
        elif y>130:keys['up']=True
        step(keys,4)
        for j in range(2):step({},2)
    return False
def reenter(maxit=250):
    for i in range(maxit):
        r=room()
        if r=='room_tundra_iceentrance':return True
        x,y=pos()
        keys={'right':True}
        if r=='room_tundra_lesserdog':
            if y<126:keys['down']=True
            elif y>136:keys['up']=True
        step(keys,5)
    return room()=='room_tundra_iceentrance'
def restore():
    for i in range(120):
        if room()!='room_tundra_icehole':break
        p0=pos()
        step({'up':True},10)
        if pos()==p0:
            step({'left':True},10)
            if pos()==p0:step({'right':True},10)
def reset_board():
    if room()=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()!='room_tundra_iceentrance':reenter()
    return room()=='room_tundra_iceentrance'

# ============ PHASE 0: reset to pristine board ============
log('phase0 reset, room',room(),pos())
r=reset_board()
log('reset done',r,pos(),room())
s,named=scan('baseline')
stepper.save(obs,'xf_baseline')
# ============ PHASE 1: measure snow strip - walk south ============
log('phase1 walk-south measurement')
ys=[]
for i in range(60):
    x,y=pos()
    keys={'down':True}
    if x>28:keys['left']=True
    step(keys,4)
    step({},2)
    p=pos()
    ys.append(p)
    if room()!='room_tundra_iceentrance':
        log('LEFT ROOM walking south at',p,room())
        break
    if len(ys)>4 and ys[-1]==ys[-2]==ys[-3]:
        log('south walk stuck at',p)
        break
log('south track',ys)
log('done phases, pos',pos(),room(),round(time.time()-t0,1))
