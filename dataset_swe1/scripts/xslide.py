"""wall-slide maze navigator: continuous east with alternating vertical jiggle.
slides along walls and slips into openings. never backtracks west."""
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
def keys(k,n):
    global obs
    obs=env.step({'keys':k,'hold_frames':n})[0]
def press(k,n=2):
    global obs
    obs=env.press(k,n)
def room():return S().get('room_name')
def inbattle():return S().get('in_battle') in (1,'1',True)
def battle_pass():
    log('BATTLE - mashing hp',S().get('hp'))
    for _ in range(400):
        if not inbattle():log('battle end hp',S().get('hp'),'kills',S().get('kills'));return
        press('z',2);time.sleep(0.14)
    log('battle stuck')
lastroom=room()
log('slide start',lastroom,'px',S().get('px'),'py',S().get('py'))
amp=3
bestx=S().get('px') or 0
for it in range(2400):
    if inbattle():
        battle_pass();continue
    r=room()
    if r!=lastroom:
        log('ROOM',lastroom,'->',r,'px',S().get('px'),'py',S().get('py'),'plot',S().get('plot'),'hp',S().get('hp'))
        lastroom=r
        bestx=S().get('px') or 0
    # east push with vertical jiggle (down phase then up phase)
    keys({'right':True,'down':True},8)
    keys({'right':True},5)
    keys({'right':True,'up':True},8)
    keys({'right':True},5)
    if it%6==5:press('z',2)
    xn=S().get('px') or 0
    if xn>bestx+6:
        bestx=xn
        if it%20==0:log('progress px',xn,'py',S().get('py'),'room',room())
    if it%120==119:
        log('status it',it,'px',xn,'py',S().get('py'),'room',room())
    # vertical escape when x-stalled: try climbing fully up, else descending fully down
    if xn<=bestx+2 and it%14==13:
        xpre=xn
        for _ in range(6):
            keys({'up':True},12)
            keys({'right':True},8)
        if (S().get('px') or 0)>xpre+8:
            log('climb-escape px',S().get('px'),'py',S().get('py'))
            continue
        for _ in range(12):
            keys({'down':True},12)
            keys({'right':True},8)
        if (S().get('px') or 0)>xpre+8:
            log('descend-escape px',S().get('px'),'py',S().get('py'))
            continue
log('slide end room',room(),'px',S().get('px'),'py',S().get('py'),'plot',S().get('plot'))
