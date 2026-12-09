"""Probe walking control in NE corner after north lane east. Tests small-step walk responses."""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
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
print('start',pos(),room(),flush=True)
reset_board()
print('reset done',pos(),flush=True)
# chain to NE: replicate s0-s7 - but entry varies; use up-first chain
SEQ=['up','right','left','up','left','right','up','right']
for si,d in enumerate(SEQ):
    end,stt=slide(d)
    if stt!='rest':print(f's{si} FAILED');sys.exit()
print('at NE end',pos(),flush=True)
save(obs,'ne_end')
# TEST WALKING: small presses each direction, measure position response
for d in ['down','left','right','up']:
    p0=pos()
    obs=step(env,{d:True},3)[0]  # 3 frames = 9px if walking
    for j in range(6):obs=step(env,{},2)[0]
    p1=pos()
    print(f'walktest {d}: {p0} -> {p1} room{room()}',flush=True)
    if room()!='room_tundra_iceentrance':break
print('done',pos(),room())
