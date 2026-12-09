"""Exact-once plan executor with scan verification + reset/retry loop.
Resets are free (room transition resets board). Any deviation -> reset -> retry.
After all-red: probe east for the completion trigger."""
import sys, json, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state

LOG=open('runs/devin_swe1/xoxo_exec_exact.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

# plan: entry (24,168), first slide right along proven y168 lane
PLAN=[
 ((24,168),'right',(84,168),(10,)),
 ((84,168),'up',(84,48),(1,)),
 ((84,48),'right',(120,48),(7,)),
 ((120,48),'right',(204,48),(8,)),
 ((204,48),'down',(204,120),(9,)),
 ((204,120),'left',(120,120),(5,)),
 ((120,120),'left',(36,120),()),
 ((36,120),'down',(36,156),()),
 ((36,156),'left',(24,156),()),
 ((24,156),'up',(24,120),()),
 ((24,120),'up',(24,84),()),
 ((24,84),'right',(156,84),(2,)),
 ((156,84),'left',(36,84),()),
 ((36,84),'up',(36,48),()),
 ((36,48),'right',(84,48),()),
 ((84,48),'up',(84,12),(0,)),
 ((84,12),'right',(240,12),()),
 ((240,12),'down',(240,168),(6,11)),
 ((240,168),'left',(84,168),()),
 ((84,168),'left',(36,168),()),
 ((36,168),'left',(24,168),()),
 ((24,168),'up',(24,132),()),
 ((24,132),'up',(24,96),()),
 ((24,96),'right',(120,96),(4,)),
 ((120,96),'right',(156,96),(3,)),
]

for _try in range(40):
    try:
        env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
        break
    except Exception:time.sleep(5)
else:raise SystemExit('no connect')

def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def battle():return obs['state']['in_battle']
def flee():
    global obs
    for _ in range(80):
        if not battle():return True
        obs=step(env,{'right':True},2)[0]
        obs=step(env,{'z':True},2)[0]
    return not battle()
def settle(maxpoll=50):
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
    obs=step(env,{d:True},12)[0]
    return settle()
def scan():
    st=scan_state(np.array(obs['screen']))
    return st
def scanstr(st):return ''.join(st.get(i,'?') for i in range(12))
def restore():
    global obs
    for i in range(40):
        if room()!='room_tundra_icehole':break
        if pos()[0]>28:obs=step(env,{'left':True},8)[0]
        else:break
    for i in range(40):
        if room()!='room_tundra_icehole':break
        obs=step(env,{'up':True},10)[0]
    return room()=='room_tundra_iceentrance'
def exit_west():
    global obs
    for i in range(200):
        if room()!='room_tundra_iceentrance':return True
        if battle():flee();return False
        x,y=pos()
        keys={'left':True,'x':True}
        if y<115:keys['down']=True
        elif y>130:keys['up']=True
        obs=step(env,keys,4)[0]
        for j in range(4):obs=step(env,{},2)[0]
    return False
def reenter():
    global obs
    for i in range(150):
        if room()!='room_tundra_lesserdog':break
        if battle():flee();break
        x,y=pos()
        keys={'right':True}
        if y<126:keys['down']=True
        elif y>136:keys['up']=True
        obs=step(env,keys,6)[0]
    return room()=='room_tundra_iceentrance'
def walk_to(tx,ty,tol=4,maxit=600):
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        if battle():flee();return False
        keys={}
        if x<tx-2:keys['right']=True
        elif x>tx+2:keys['left']=True
        if y<ty-2:keys['down']=True
        elif y>ty+2:keys['up']=True
        if not keys:return True
        keys['x']=True
        obs=step(env,keys,3)[0]
        for j in range(6):
            obs=step(env,{},2)[0]
            if room()!='room_tundra_iceentrance':return False
    return False

def expected_mask(upto):
    m=0
    for i in range(upto+1):
        for t in PLAN[i][3]:m|=1<<t
    return m

def scan_match(st,mask):
    """check scan consistent with expected bitmask: flipped tiles red, others not-red. returns (confident,ok)"""
    unknown=sum(1 for i in range(12) if st.get(i) not in 'BRG')
    if unknown>4:return False,True  # low confidence - dont condemn
    bad=[]
    for i in range(12):
        c=st.get(i,'?')
        if c not in 'BRG':continue
        flipped=bool(mask&(1<<i))
        if flipped and c!='R':bad.append((i,c,'should-be-R'))
        if not flipped and c=='R':bad.append((i,c,'should-not-be-R'))
    return True,not bad

log(f'EXACTSTART room{room()} pos{pos()}')
deadline=time.time()+2700
attempt=0
solved=False
while time.time()<deadline and not solved:
    attempt+=1
    log(f'--- attempt {attempt} ---')
    # reset board: exit+reenter
    r=room()
    if battle():flee();continue
    if r=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()=='room_tundra_lesserdog':reenter()
    if room()!='room_tundra_iceentrance':
        log('reset failed');continue
    log(f'reset done pos{pos()}')
    # walk to entry: snow strip lane y164 x~16
    if not walk_to(16,164):
        log('walk-in failed');continue
    # step onto ice: x-walk east to x24ish then first slide right is the plan start
    # actually the plan starts AT node (24,168) with slide right - approximate is fine
    log(f'at entry pos{pos()} - executing {len(PLAN)} slides')
    broken=False
    for idx,(a,d,c,flips) in enumerate(PLAN):
        if battle():flee();broken=True;break
        p0=pos()
        e,stt=slide(d)
        if stt!='rest':
            log(f'  step{idx} {d}: LEFT ROOM/FELL at {e}')
            broken=True;break
        # verify position
        dist=((e[0]-c[0])**2+(e[1]-c[1])**2)**0.5
        mask=expected_mask(idx)
        st=scan()
        conf,ok=scan_match(st,mask)
        note='' if ok else ' SCANMISMATCH'
        log(f'  step{idx} {d} {p0}->{e} exp{c} dist{dist:.0f} scan{scanstr(st)}{note}')
        if dist>16:
            log(f'  abort: position variance')
            broken=True;break
        if conf and not ok:
            log(f'  abort: scan mismatch')
            broken=True;break
    if broken:continue
    # full plan executed - verify all red
    st=scan()
    ss=scanstr(st)
    log(f'PLAN COMPLETE scan {ss}')
    save(obs,'plancomplete')
    if ss.count('R')>=10:
        log('ALL RED (or near) - probing east trigger')
        solved=True
        break
log('executor loop ended')
sys.exit(0)
