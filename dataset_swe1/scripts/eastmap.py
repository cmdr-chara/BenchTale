"""Map east region lanes: what happens sliding east from x242 positions and x200 positions."""
import sys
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
def slidechain(d,label):
    """slide d and keep re-pressing while progress is made, log each segment"""
    global obs
    for rep in range(5):
        p0=pos()
        obs=step(env,{d:True},12)[0]
        end,stt=settle()
        print(f'{label} rep{rep} {d}: {p0}->{end} [{stt}] room{room()}',flush=True)
        if stt!='rest' or end==p0:break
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
reset_board();walk_to(17,112)
# navigate to NE corner (242,22) via proven chain
for d in ['up','right','left','up','left','right','up','left','right','right']:
    if room()!='room_tundra_iceentrance':break
    p0=pos()
    obs=step(env,{d:True},12)[0]
    end,stt=settle()
    print(f'nav {d}: {p0}->{end}',flush=True)
print('at NE?',pos(),flush=True)
save(obs,'em_ne')
# TEST 1: east continuation from (242,22)
slidechain('right','E-from-NE')
if room()!='room_tundra_iceentrance':
    print('left room during test1',room(),flush=True)
else:
    save(obs,'em_test1end')
# if still in room, test south/east continuations
if room()=='room_tundra_iceentrance':
    slidechain('down','down-after-test1')
    slidechain('right','E-after-down')
print('FINAL',pos(),room(),flush=True)
