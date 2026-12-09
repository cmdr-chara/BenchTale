"""CLOSED-LOOP solver: scan exact states, solve remaining parity online from current
position using measured edges, execute ONE edge, rescan, repeat. Corrects all error
sources as they happen. Falls reset: avoid edges that ever fell."""
import sys, json, time, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state
from collections import Counter

LOG=open('runs/devin_swe1/xoxo_cl2.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

data=json.load(open('runs/devin_swe1/xoxo_clean_edges.json'))
edgesraw={}
DEADLY=set()
for k,v in data.items():
    ns,d=k.split('|')
    node=tuple(int(x) for x in ns.split(','))
    end=tuple(v['end'])
    edgesraw[(node,d)]=[{'end':list(end),'before':'','after':''}]
EDGES={}
for k,v in data.items():
    ns,d=k.split('|')
    node=tuple(int(x) for x in ns.split(','))
    EDGES[(node,d)]=(tuple(v['end']),tuple(v['flips']))
# deadly edges from raw measurements still apply
E=json.load(open('runs/devin_swe1/xoxo_edges2.json'))
for m in E['measurements']:
    if m['status']!='rest':
        DEADLY.add((norm12(m['start']),m['dir']))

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
    return scan_state(np.array(obs['screen']))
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

start=time.time()
log(f'CLSTART pos{pos()} room{room()}')
iters=0
while time.time()-start<2700:
    iters+=1
    if battle():flee();continue
    r=room()
    if r=='room_tundra_icehole':log('FELL');restore();continue
    if r=='room_tundra_lesserdog':reenter();continue
    if r!='room_tundra_iceentrance':
        obs=step(env,{},10)[0];continue
    st=scan()
    states=''.join(st.get(i,'?') for i in range(12))
    reds=states.count('R')
    log(f'it{iters} pos{pos()} {states} R{reds}')
    if reds>=12:
        log('ALL RED!!!');save(obs,'ALLRED')
        break
    cnt=cnt_from_scan(st)
    node=norm12(pos())
    plan=search_steps(EDGES,node,cnt,budget=3)
    if plan:
        n0,d0,e0=plan[0]
        log(f'  plan len{len(plan)} first {d0} -> {e0}')
        e,stt=slide(d0)
        if stt!='rest':log('  slide left room!')
        continue
    # no plan - exploration slide: prefer least deadly random
    log('  no plan - random safe slide')
    dirs=[d for d in ['right','up','down','left'] if (node,d) not in DEADLY]
    if dirs:
        e,stt=slide(random.choice(dirs))
        if stt!='rest':DEADLY.add((node,random.choice(dirs)))
    else:
        slide(random.choice(['right','up','down','left']))
log('CLEND')
sys.exit(0)
