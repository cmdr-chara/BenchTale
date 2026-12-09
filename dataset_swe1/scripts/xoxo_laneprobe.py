"""Comprehensive fast lane probe - map exact slide outcomes needed for plan design."""
import sys,time,json
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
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
    print(f'slide {d}: {p0} -> {end} [{stt}] {room()}',flush=True)
    return end,stt
def press(d,frames):
    global obs
    obs=step(env,{d:True},frames)[0]
def walk_to(tx,ty,tol=2,maxit=200):
    """fast: hold key for proportional frames, then correct"""
    global obs
    for i in range(maxit):
        x,y=pos()
        dx=tx-x;dy=ty-y
        if abs(dx)<=tol and abs(dy)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        if abs(dy)>tol and (abs(dy)>=abs(dx) or abs(dx)<=tol):
            d='down' if dy>0 else 'up'
            fr=max(1,min(12,(abs(dy)-tol)//3))
        else:
            d='right' if dx>0 else 'left'
            fr=max(1,min(12,(abs(dx)-tol)//3))
        press(d,fr)
        for j in range(2):obs=step(env,{},2)[0]
    return False
def restore():
    global obs
    for i in range(40):
        if room()!='room_tundra_icehole':break
        if pos()[0]>28:obs=step(env,{'left':True},8)[0]
        else:break
    for i in range(40):
        if room()!='room_tundra_icehole':break
        obs=step(env,{'up':True},10)[0]
    return room()=='room_tundra_iceentrance'

print('start',pos(),room(),flush=True)
if room()=='room_tundra_icehole':restore()
print('probe A: y46 lane east from west strip',flush=True)
if walk_to(20,46):
    slide('right')   # where does y46 lane end?
    print('probe B: from y46-end, slide down (x-end column)',flush=True)
    slide('down')
    slide('down')
print('end',pos(),room())
