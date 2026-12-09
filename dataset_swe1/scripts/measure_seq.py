"""Measure exact flip incidence of the 21-step sequence - scan after every slide."""
import sys,os
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
import win32gui
from undertale_bench.window import find_window
from stepper import connect, step, save
from tscan2 import scan_report
import numpy as np
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def fg():
    r=find_window()
    if r:
        try:win32gui.SetWindowPos(r[0],-1,0,0,0,0,0x3)
        except Exception:pass
fg()
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def settle(maxpoll=60):
    global obs
    pm=None;stable=0
    for j in range(maxpoll):
        obs=step(env,{},3)[0]
        p=pos()
        if room()!='room_tundra_iceentrance':return p,'leave'
        if p==pm:
            stable+=1
            if stable>=2:return p,'rest'
        else:stable=0
        pm=p
    return pos(),'timeout'
def slide(d):
    global obs
    p0=pos()
    obs=step(env,{d:True},12)[0]
    end,stt=settle()
    return end,stt
def scan_now():
    global obs
    fg()
    for i in range(6):obs=step(env,{},2)[0]
    scr=np.array(obs['screen'])
    s,cam,nm,res=scan_report(scr,*pos())
    return s,res
def restore():
    global obs
    for i in range(120):
        if room()!='room_tundra_icehole':break
        p0=pos()
        obs=step(env,{'up':True},10)[0]
        if pos()==p0:
            obs=step(env,{'left':True},10)[0]
            if pos()==p0:obs=step(env,{'right':True},10)[0]
def exit_west():
    global obs
    for i in range(200):
        if room()!='room_tundra_iceentrance':return True
        x,y=pos()
        keys={'left':True}
        if y<115:keys['down']=True
        elif y>130:keys['up']=True
        obs=step(env,keys,4)[0]
        for j in range(4):obs=step(env,{},2)[0]
    return False
def reenter():
    global obs
    for i in range(200):
        if room()=='room_tundra_iceentrance':return True
        if room()!='room_tundra_lesserdog':
            # wander east-ish in whatever room
            obs=step(env,{'right':True},8)[0]
            continue
        x,y=pos()
        keys={'right':True}
        if y<126:keys['down']=True
        elif y>136:keys['up']=True
        obs=step(env,keys,6)[0]
    return room()=='room_tundra_iceentrance'
def reset_board():
    if room()=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()!='room_tundra_iceentrance':reenter()
    return room()=='room_tundra_iceentrance'
def walk_to(tx,ty,tol=2,maxit=400):
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dy)>tol and (abs(dy)>=abs(dx) or abs(dx)<=tol):keys['down' if dy>0 else 'up']=True
        elif abs(dx)>tol:keys['right' if dx>0 else 'left']=True
        if not keys:return True
        obs=step(env,keys,2)[0]
        for j in range(3):obs=step(env,{},2)[0]
    return False
SEQ=['up','right','left','up','left','right','up','left','right','right','down','left','left','left','up','right','right','up','left','down','right']
print('start',pos(),room(),flush=True)
reset_board()
print('after reset',pos(),room(),flush=True)
walk_to(17,112)
print('entry',pos(),flush=True)
s0,res=scan_now()
print('scan entry:',s,flush=True)
prev=res
for si,d in enumerate(SEQ):
    if room()!='room_tundra_iceentrance':
        print(f's{si} LEFT ROOM');break
    p0=pos()
    end,stt=slide(d)
    s,res=scan_now()
    # diff flips
    changes=[]
    for ti in range(12):
        a=prev.get(ti,'.');b=res.get(ti,'.')
        if a!=b:changes.append(f't{ti}:{a}->{b}')
    print(f's{si} {d} {p0}->{end} scan:{s} {" ".join(changes)}',flush=True)
    if stt!='rest':
        print('fall - abort');break
    prev=res
print('measurement done',pos(),room())
