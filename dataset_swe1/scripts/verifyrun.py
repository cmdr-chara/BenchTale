"""THE decisive verification: foreground window, execute sequence, capture at key points."""
import sys,os
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
import win32gui
from undertale_bench.window import find_window
from stepper import connect, step, save
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def fg():
    r=find_window()
    if r:
        try:win32gui.SetForegroundWindow(r[0])
        except Exception:pass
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
    print(f'{d}: {p0}->{end} [{stt}]',flush=True)
    return end,stt
def snap(tag):
    global obs
    fg()
    for i in range(8):obs=step(env,{},2)[0]
    save(obs,tag)
    print('snap',tag,pos(),flush=True)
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
SEQ=['up','right','left','up','left','right','up','left','right','right','down','left','left','left','up','right','right','up','left','down','right']
print('start',pos(),room(),flush=True)
reset_board();walk_to(17,112)
print('entry',pos(),flush=True)
snap('vr_entry')
for si,d in enumerate(SEQ):
    if room()!='room_tundra_iceentrance':
        print('left room at s',si);break
    end,stt=slide(d)
    if stt!='rest':print('fall at s',si);break
    if si in (1,2,5,6,8,9,10,11,13,16,17,18,20):
        snap(f'vr_s{si}')
print('seq done',pos(),room(),flush=True)
snap('vr_final')
print('plot',obs['state']['plot'])
