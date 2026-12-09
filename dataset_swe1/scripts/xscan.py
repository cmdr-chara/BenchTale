"""scan-traverse: push east/west to walls, vertical-scan at walls for openings.
walkway-pier topology: horizontal corridors at discrete heights connected by piers.
scans AT the wall without retreating. logs everything."""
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
def pos():return (S().get('px') or 0),(S().get('py') or 0)
def battle_pass():
    log('BATTLE hp',S().get('hp'))
    for _ in range(400):
        if not inbattle():log('battle end hp',S().get('hp'),'kills',S().get('kills'));return
        press('z',2);time.sleep(0.14)
def push(d,frames=10,times=3):
    for _ in range(times):keys({d:True},frames)
def scan_for(dirc):
    """at current wall: sweep full vertical range probing dirc. returns True if progressed."""
    horiz='right' if dirc=='E' else 'left'
    ax=0 if dirc=='E' else 1  # progress measure sign uses pos change direction
    # climb to top hugging wall
    for _ in range(14):
        keys({'up':True},6)
        keys({horiz:True},4)
    bestx,_=pos()
    for k in range(40):
        keys({'down':True},4)
        keys({horiz:True},4)
        x0,y0=pos()
        keys({horiz:True},10)
        x1,y1=pos()
        prog=(x1-x0) if dirc=='E' else (x0-x1)
        if prog>8:
            log('scan',dirc,'open at',x1,y1)
            return True
    return False
lastroom=room()
log('scan start',lastroom,'px',pos())
dirc='E'
wcount=[0]
for it in range(600):
    if inbattle():
        battle_pass();continue
    r=room()
    if r!=lastroom:
        log('ROOM',lastroom,'->',r,'px',pos(),'plot',S().get('plot'),'hp',S().get('hp'))
        lastroom=r
    if it%5==4:press('z',2)
    horiz='right' if dirc=='E' else 'left'
    x0,y0=pos()
    push(horiz,10,3)
    x1,y1=pos()
    prog=(x1-x0) if dirc=='E' else (x0-x1)
    if prog>10:
        continue
    # at wall: scan for opening
    if scan_for(dirc):
        continue
    # no opening: migrate DOWNWARD aggressively (piers zigzag down), then retry east.
    y0=pos()[1]
    for _ in range(10):
        keys({'down':True},10)
        keys({'down':True,'right':True},5)
    y1=pos()[1]
    if y1>y0+20:
        log('descended',y0,'->',y1,'at',pos())
        dirc='E'
        continue
    # cannot descend: try climbing
    for _ in range(10):
        keys({'up':True},10)
        keys({'up':True,'right':True},5)
    y2=pos()[1]
    if y2<y1-20:
        log('climbed',y1,'->',y2,'at',pos())
        dirc='E'
        continue
    # truly stuck vertically: brief west retreat then re-scan east
    log('west retreat at',pos())
    for _ in range(6):keys({'left':True},10)
    dirc='E'

log('scan end room',room(),'px',pos(),'plot',S().get('plot'))
