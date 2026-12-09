"""waterfall explorer: walk east with weave+zmash, log room transitions and state.
handles random battles pacifist-style: mash through act/spare-ish with z, flee attempt.
logs everything to xexplore.log for sparse monitoring."""
import sys,ast,time
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from undertale_bench import ipc as _ipc
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(n):
    try:Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
    except Exception:pass
def S():return obs['state']
out=open('runs/devin_swe1/xexplore.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def os_arrow(key):
    for _ in range(10):
        try:_susp.resume(env._pid)
        except Exception:pass
    _ipc._focus_game()
    time.sleep(0.08)
    _ipc._os_key(key,True)
    time.sleep(0.1)
    _ipc._os_key(key,False)
    time.sleep(0.25)
def press(k,n=3):
    global obs
    obs=env.press(k,n)
def stepwait(fr=4):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
def hold(d,n):
    global obs
    obs=env.step({'keys':{d:True},'hold_frames':n})[0]
def room():return S().get('room_name')
def inbattle():return S().get('in_battle') in (1,'1',True)
def hp():
    try:return int(S().get('hp'))
    except Exception:return 0
def soul():return S().get('soul_x'),S().get('soul_y')
def battle_escape():
    """pacifist battle handler: mash z; try mercy/spare via menu when at main menu."""
    log('BATTLE hp',hp())
    for i in range(400):
        if not inbattle():
            log('battle over hp',hp(),'kills',S().get('kills'))
            return
        sx,sy=soul()
        if sy is not None and 440<=sy<=452:
            # main menu: navigate to mercy (x513) and try spare/flee
            for _ in range(16):
                sx,sy=soul()
                if sx is None or sy is None or not (440<=sy<=452):break
                if abs(sx-513)<=8:break
                d='right' if sx<513 else 'left'
                press(d,3)
                time.sleep(0.12)
                stepwait(2)
            press('z',4)
            stepwait(4)
            press('z',4)
            stepwait(4)
        else:
            press('z',2)
            time.sleep(0.15)
            stepwait(2)
    log('battle loop exhausted')
lastroom=room()
log('explorer start room',lastroom,'plot',S().get('plot'),'hp',hp())
lastpx=0;stall=0
for i in range(3000):
    if inbattle():
        battle_escape()
        continue
    r=room()
    if r!=lastroom:
        log('room',lastroom,'->',r,'px',S().get('px'),'py',S().get('py'),'plot',S().get('plot'),'hp',hp())
        snap(f'xroom_{r}')
        lastroom=r
    hold('right',11)
    press('z',2)
    time.sleep(0.05)
    px=S().get('px') or 0
    if px<=lastpx+2:stall+=1
    else:stall=0
    lastpx=px
    if stall>=3:
        for d in ('up','down','down','up','up','down'):
            hold(d,14)
            hold('right',11)
            if (S().get('px') or 0)>lastpx+4:break
        stall=0
log('explorer done room',room(),'plot',S().get('plot'),'kills',S().get('kills'))
