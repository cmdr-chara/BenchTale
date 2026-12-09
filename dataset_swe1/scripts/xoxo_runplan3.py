"""Execute the saved solution plan. Reset room first for all-blue, walk to start,
execute slides blindly, scan-verify at end. Logs per-slide actual positions."""
import sys, json, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state

LOG=open('runs/devin_swe1/xoxo_runplan3.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

plan=json.load(open('runs/devin_swe1/xoxo_plan3.json'))
startnode=tuple(plan['start'])
steps=[(tuple(a),d,tuple(c)) for a,d,c in plan['plan']]
log(f'PLAN start{startnode} steps{len(steps)}')

for _try in range(30):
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
    return ''.join(st.get(i,'?') for i in range(12))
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

# phase 1: reset tiles - exit west and reenter
log('resetting room')
r=room()
if r=='room_tundra_icehole':restore()
if room()=='room_tundra_iceentrance':
    exit_west()
if room()=='room_tundra_lesserdog':
    reenter()
log(f'after reset: {room()} {pos()} scan {scan() if room()=="room_tundra_iceentrance" else "n/a"}')

# phase 2: walk on snow to start node region
def walk_to(tx,ty,tol=6,maxit=500):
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

tx,ty=startnode
tx=max(tx,10); ty=164  # exact safe lane y164
log(f'walking to start ({tx},{ty})')
ok=walk_to(tx,ty)
log(f'walk result {ok} pos{pos()}')

# phase 3: execute slides
for idx,(a,d,c) in enumerate(steps):
    if battle():
        log(f'step{idx} BATTLE - fleeing, plan likely broken')
        if not flee():break
    p=pos()
    e,stt=slide(d)
    log(f'step{idx} {d} from{p} -> {e} (expected {c}) {stt}')
    if stt!='rest':
        log(f'plan broken at step{idx} - left room/fell')
        save(obs,'planbroken')
        break
else:
    log('plan fully executed')
# phase 4: verify
if room()=='room_tundra_iceentrance':
    sc=scan()
    reds=sc.count('R')
    log(f'FINAL SCAN {sc} red{reds}')
    save(obs,'finalscan')
log('RUNEND')
sys.exit(0)
