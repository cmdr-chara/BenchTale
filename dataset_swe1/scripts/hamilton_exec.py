"""Execute the Hamiltonian path solution with scan verification.
Path: K(80,180) L(240,180) B(240,40) A(80,40) C(80,60) D(120,60) E(200,60) J(200,140) I(120,140) G(120,120) H(160,120) F(160,100) then EAST exit y100.
Slides: E,E,N,W,S,E,E,S,W,N,E,N then final E exit."""
import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
import win32gui
from undertale_bench.window import find_window
import undertale_bench.suspend as susp
import win32process
from undertale_bench import UndertaleEnv
import numpy as np
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
def fresh_connect():
    found=[]
    win32gui.EnumWindows(cb,found)
    _,pid=win32process.GetWindowThreadProcessId(found[0])
    for i in range(12):
        try:susp.resume(pid)
        except Exception:pass
    time.sleep(1.5)
    env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=2,battle_step_frames=2)
    env._attach()
    st=env.ipc.wait_state(timeout=15)
    try:susp.suspend(pid)
    except Exception:pass
    env._paused=True
    try:win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
    except Exception:pass
    return env,env._obs(st),pid
env,obs,pid=fresh_connect()
def fg():
    try:win32gui.SetWindowPos(find_window()[0],-1,0,0,0,0,0x3)
    except Exception:pass
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def step(keys,n):
    global obs
    obs=env.step({'keys':keys,'hold_frames':n})[0]
    return obs
def settle(maxpoll=80):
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
def slide(d):
    p0=pos()
    step({d:True},12)
    end,stt=settle()
    print(f'  slide {d}: {p0}->{end} [{stt}]',flush=True)
    return end,stt
def scan_now():
    from tscan2 import scan_report
    fg()
    for i in range(5):step({},2)
    scr=np.array(obs['screen'])
    s,cam,nm,res=scan_report(scr,*pos())
    return s,res
def restore():
    for i in range(120):
        if room()!='room_tundra_icehole':break
        p0=pos()
        step({'up':True},10)
        if pos()==p0:
            step({'left':True},10)
            if pos()==p0:step({'right':True},10)
def exit_west():
    for i in range(200):
        if room()!='room_tundra_iceentrance':return True
        x,y=pos()
        keys={'left':True}
        if y<115:keys['down']=True
        elif y>130:keys['up']=True
        step(keys,4)
        for j in range(4):step({},2)
    return False
def reenter():
    for i in range(200):
        if room()=='room_tundra_iceentrance':return True
        if room()!='room_tundra_lesserdog':
            step({'right':True},8);continue
        x,y=pos()
        keys={'right':True}
        if y<126:keys['down']=True
        elif y>136:keys['up']=True
        step(keys,6)
    return room()=='room_tundra_iceentrance'
def reset_board():
    if room()=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()!='room_tundra_iceentrance':reenter()
    return room()=='room_tundra_iceentrance'
def walk_to(tx,ty,tol=2,maxit=500):
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dy)>tol and (abs(dy)>=abs(dx) or abs(dx)<=tol):keys['down' if dy>0 else 'up']=True
        elif abs(dx)>tol:keys['right' if dx>0 else 'left']=True
        if not keys:return True
        step(keys,2)
        for j in range(3):step({},2)
    return False
print('start',pos(),room(),flush=True)
print('reset:',reset_board(),pos(),room(),flush=True)
# scan baseline - positions of pads in state coords discovered empirically
s,res=scan_now()
print('baseline scan:',s,flush=True)
# SAVE position info - figure out entry navigation
# First: measure where the west snow strip is and what rows pads stop at
# Experiment: slide east at current row, record stop pos, scan flips
