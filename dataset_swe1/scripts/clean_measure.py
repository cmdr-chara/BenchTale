"""Clean flip measurement - reset first, then measure x80up + re-press + north lane + x240."""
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
    for i in range(40):
        if room()!='room_tundra_icehole':break
        if pos()[0]>28:obs=step(env,{'left':True},8)[0]
        else:break
    for i in range(40):
        if room()!='room_tundra_icehole':break
        obs=step(env,{'up':True},10)[0]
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
ok=reset_board()
print('reset',ok,pos(),flush=True)
save(obs,'cm_reset')
# TEST 1: y163 east then x80up - does tile1 flip? does it reach tile0?
if walk_to(18,163):
    print('at y163 entry',pos(),flush=True)
    slide('right')  # y163 east -> x80ish
    save(obs,'cm_y163end')
    slide('up')     # x80 column up
    save(obs,'cm_x80up1')
    print('after x80up at',pos(),flush=True)
    slide('up')     # re-press - continue?
    save(obs,'cm_x80up2')
    print('after re-up at',pos(),flush=True)
    slide('up')     # once more if needed
    save(obs,'cm_x80up3')
    print('after up3 at',pos(),flush=True)
    # TEST 2: north lane east - tile6?
    slide('right')
    save(obs,'cm_northlane')
    print('after north lane at',pos(),flush=True)
print('done',pos(),room())
