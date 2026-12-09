"""maze navigator: east-seeking with vertical scan when blocked. logs transitions."""
import sys,time
sys.path.insert(0,'env')
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
env=UndertaleEnv(mode='real-time',obs_screen=False,step_frames=6,battle_step_frames=3)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
obs=env._obs(env.ipc.wait_state(timeout=15))
def S():return obs['state']
def log(*a):print(*a,flush=True)
def hold(d,n):
    global obs
    obs=env.step({'keys':{d:True},'hold_frames':n})[0]
def press(k,n=3):
    global obs
    obs=env.press(k,n)
def room():return S().get('room_name')
def inbattle():return S().get('in_battle') in (1,'1',True)
def battle_pass():
    log('BATTLE - mashing')
    for _ in range(300):
        if not inbattle():log('battle end hp',S().get('hp'));return
        press('z',2);time.sleep(0.15)
    log('battle stuck')
lastroom=room()
log('maze start',lastroom,'px',S().get('px'),'py',S().get('py'))
for it in range(900):
    if inbattle():
        battle_pass();continue
    r=room()
    if r!=lastroom:
        log('ROOM',lastroom,'->',r,'px',S().get('px'),'py',S().get('py'),'plot',S().get('plot'),'hp',S().get('hp'))
        lastroom=r
    x0=S().get('px') or 0
    for _ in range(3):hold('right',12)
    xn=S().get('px') or 0
    if xn>x0+8:
        continue
    # blocked: scan vertically for east passage
    found=False
    for _ in range(4):hold('up',8)
    for k in range(14):
        for _ in range(2):hold('down',4)
        xa=S().get('px') or 0
        for _ in range(3):hold('right',12)
        if (S().get('px') or 0)>xa+10:
            found=True
            log('scan-east open iter',it,'y',S().get('py'))
            break
        for _ in range(3):hold('left',12)
    if not found:
        # maybe the path is vertical here: try full down or full up
        y0=S().get('py') or 0
        for _ in range(6):hold('down',12)
        if abs((S().get('py') or 0)-y0)>30:
            log('went down iter',it,'py',S().get('py'))
            continue
        for _ in range(12):hold('up',12)
        if abs((S().get('py') or 0)-y0)>30:
            log('went up iter',it,'py',S().get('py'))
            continue
        log('fully stuck iter',it,'px',S().get('px'),'py',S().get('py'),'room',room())
        break
    press('z',2)
log('maze end room',room(),'px',S().get('px'),'py',S().get('py'),'plot',S().get('plot'))
