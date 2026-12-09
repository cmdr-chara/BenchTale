"""right-hand-rule maze solver: follows the right wall. collision-sensed via position.
fully autonomous, weaves z-mash, handles battles, logs transitions."""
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
def pos():return S().get('px') or 0,S().get('py') or 0
def battle_pass():
    log('BATTLE hp',S().get('hp'))
    for _ in range(400):
        if not inbattle():log('battle end hp',S().get('hp'),'kills',S().get('kills'));return
        press('z',2);time.sleep(0.14)
    log('battle stuck')
# direction vectors: 0=E 1=S 2=W 3=N
DIRS={'E':(1,0),'S':(0,1),'W':(-1,0),'N':(0,-1)}
ORDER=['E','S','W','N']
KEY={'E':'right','S':'down','W':'left','N':'up'}
def try_move(d,frames=9):
    x0,y0=pos()
    keys({KEY[d]:True},frames)
    x1,y1=pos()
    dx,dy=DIRS[d]
    prog=(x1-x0)*dx+(y1-y0)*dy
    return prog>3,(x1,y1)
def rhf_step(heading):
    idx=ORDER.index(heading)
    # preference: right-hand, forward, left, back
    prefs=[ORDER[(idx+1)%4],heading,ORDER[(idx-1)%4],ORDER[(idx+2)%4]]
    for j,d in enumerate(prefs):
        ok,_=try_move(d)
        if ok:
            return d
    return heading
lastroom=room()
log('wall start',lastroom,'px',pos())
heading='E'
for it in range(4000):
    if inbattle():
        battle_pass();continue
    r=room()
    if r!=lastroom:
        log('ROOM',lastroom,'->',r,'px',pos(),'plot',S().get('plot'),'hp',S().get('hp'))
        lastroom=r
    heading=rhf_step(heading)
    if it%5==4:press('z',2)
    if it%80==79:log('status it',it,'px',pos(),'h',heading,'room',room())
log('wall end room',room(),'px',pos(),'plot',S().get('plot'))
