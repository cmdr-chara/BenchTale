"""Test: does touching the east edge reset tiles? flip t2 first, touch east edge, scan t2."""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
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
    print(f'slide {d}: {p0} -> {end} [{stt}]',flush=True)
    return end,stt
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
    for i in range(150):
        if room()!='room_tundra_lesserdog':break
        x,y=pos()
        keys={'right':True}
        if y<126:keys['down']=True
        elif y>136:keys['up']=True
        obs=step(env,keys,6)[0]
    return room()=='room_tundra_iceentrance'
def reset_board():
    if room()=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()=='room_tundra_lesserdog':reenter()
    return room()=='room_tundra_iceentrance'
def scanlog(tag):
    from tscan import scan as ts
    out,clus,off=ts(np.array(obs['screen']))
    print(f'{tag} scan: '+''.join(out.get(i,'.') for i in range(12))+f' off{off} nclus{len(clus)}',flush=True)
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
print('start',pos(),room(),flush=True)
reset_board()
print('reset done',pos(),flush=True)
# flip t2 via y82 lane: up then right then left back
slide('up');slide('right')
save(obs,'tt_aftert2')
scanlog('after t2 flip attempt')
# settle longer then scan again (camera settle test)
for i in range(20):obs=step(env,{},3)[0]
save(obs,'tt_settled')
scanlog('settled')
# now navigate to east edge x240 WITHOUT crossing mid lanes: use north lanes same as sequence
slide('left');slide('up');slide('left');slide('right');slide('up');slide('right')
print('at NE?',pos(),flush=True)
slide('down')  # x240 down the east edge - THE TRIGGER TOUCH TEST
save(obs,'tt_aftereast')
scanlog('after east edge')
for i in range(20):obs=step(env,{},3)[0]
save(obs,'tt_aftereast_settled')
scanlog('east settled')
print('done',pos(),room())
