"""Instrumented measurement: scan tiles before/after every slide -> exact per-edge flip incidence.
Falls irrelevant - deltas are what matter. Frontier-prioritized, writes incrementally."""
import sys, json, os, time, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state

LOG=open('runs/devin_swe1/xoxo_measure2.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

DATA='runs/devin_swe1/xoxo_edges2.json'
E=json.load(open(DATA)) if os.path.exists(DATA) else {'measurements':[]}
def savedata():json.dump(E,open(DATA,'w'))

for _try in range(30):
    try:
        env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
        break
    except Exception:
        import time as _t;_t.sleep(5)
else:
    raise SystemExit('cannot connect')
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

def scan():
    st=scan_state(np.array(obs['screen']))
    return ''.join(st.get(i,'?') for i in range(12))

def slide_instrumented(d):
    global obs
    s=pos()
    before=scan()
    obs=step(env,{d:True},12)[0]
    e,st=settle()
    if st!='rest':
        return s,e,st,before,None
    after=scan()
    return s,e,st,before,after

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

random.seed()
start=time.time()
log(f'M2START pos{pos()} room{room()}')
iters=0
measured=set()
for m in E['measurements']:
    measured.add((tuple(m['start']),m['dir']))
while time.time()-start<2400:
    iters+=1
    if battle():flee();continue
    r=room()
    if r=='room_tundra_icehole':restore();continue
    if r=='room_tundra_lesserdog':reenter();continue
    if r!='room_tundra_iceentrance':
        obs=step(env,{},10)[0];continue
    p=pos()
    # prefer unmeasured directions near current pos
    cands=[]
    for d in ['right','up','down','left']:
        key=(tuple(p),d)
        if key not in measured:cands.append(d)
    if cands:
        d=random.choice(cands)
    else:
        d=random.choice(['right','up','down','left'])
    s,e,st,before,after=slide_instrumented(d)
    rec={'start':list(s),'dir':d,'end':list(e),'status':st,'before':before,'after':after}
    E['measurements'].append(rec)
    measured.add((tuple(s),d))
    if st=='rest' and before and after:
        flips=[i for i in range(12) if before[i]!=after[i]]
        log(f'{s} {d} -> {e} flips{flips}')
    else:
        log(f'{s} {d} -> {st}')
    if iters%8==0:savedata()
savedata()
log(f'M2END measurements{len(E["measurements"])}')
sys.exit(0)
