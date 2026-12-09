"""Decisive reflip test using red-ring detection: flip t2 east, scan; west back, scan."""
import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def redscan(tag):
    # count bright-red saturated pixels clusters
    scr=np.array(obs['screen'].convert('RGB') if hasattr(obs['screen'],'convert') else obs['screen'])
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    redmask=(r>150)&(r-g>60)&(r-b>60)
    nred=redmask.sum()
    print(f'{tag}: redpixels {nred} pos{pos()}',flush=True)
    return nred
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
    print(f'{d}: {p0}->{end} [{stt}]',flush=True)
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
print('start',pos(),room(),flush=True)
reset_board()
print('reset',pos(),flush=True)
redscan('baseline')
slide('up')
redscan('after-up')
slide('right')   # east y82 crossing t2
save(obs,'rs_east')
redscan('after-east-t2cross')
slide('left')    # west recrossing
save(obs,'rs_west')
redscan('after-west-recross')
slide('left')    # west again (no tile2 contact)
redscan('after-left2')
