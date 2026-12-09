"""XOXO ice puzzle master solver.
Phase map: empirical measurement of tiles + slide edges via flip-event tracking.
Flip detection: saturated tile colors are unique in the scene - any change in their
per-region counts means a flip. Player state pos at that moment = tile position.
"""
import sys, json, os, time, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np

LOG = open('runs/devin_swe1/xoxo_master.log','a')
def log(m):
    LOG.write(m+'\n'); LOG.flush(); print(m, flush=True)

DATA='runs/devin_swe1/xoxo_data.json'
data = json.load(open(DATA)) if os.path.exists(DATA) else {'flips':[], 'edges':[], 'nodes':{}}

def savedata():
    json.dump(data, open(DATA,'w'))

def colorcount(scr):
    r=scr[:,:,0].astype(int);g=scr[:,:,1].astype(int);b=scr[:,:,2].astype(int)
    blue=int(((b>150)&(b-r>70)&(b-g>70)).sum())
    red=int(((r>150)&(r-g>90)&(r-b>90)).sum())
    green=int(((g>120)&(g-r>60)&(g-b>60)).sum())
    return blue,red,green

env,obs = connect(step_frames=2, battle_step_frames=2, obs_screen=True)

def pos(): return obs['state'].get('px'), obs['state'].get('py')
def room(): return obs['state'].get('room_name')
def battle(): return obs['state'].get('in_battle')

def flee():
    for _ in range(60):
        if not battle(): return True
        obs2 = step(env, {'right':True}, 2)[0]
        globals()['obs']=obs2
        obs2 = step(env, {'z':True}, 2)[0]
        globals()['obs']=obs2
    return not battle()

def wait_rest(maxf=200):
    """step empty until position stable or fall/transition. returns ('rest',x,y) or ('fall',...) or ('leave',...)"""
    last=None; stable=0
    for i in range(maxf//4):
        globals()['obs'] = step(env, {}, 4)[0]
        if room()!='room_tundra_iceentrance': return ('leave',)+pos()
        p=pos()
        if p==last:
            stable+=1
            if stable>=3: return ('rest',)+p
        else:
            stable=0
        last=p
    return ('timeout',)+pos()

def slide(direction, hold=14):
    """hold direction key, release, watch flips frame by frame, wait for rest.
    returns dict with start,end,flips(pos list),status"""
    global obs
    sx,sy = pos()
    flips=[]
    bc = colorcount(np.array(obs['screen']))
    # hold phase
    for i in range(hold//2):
        obs = step(env, {direction:True}, 2)[0]
        nc = colorcount(np.array(obs['screen']))
        if nc!=bc:
            flips.append(pos())
            bc=nc
        if room()!='room_tundra_iceentrance':
            return {'start':(sx,sy),'end':pos(),'flips':flips,'status':'leave'}
    # release + drift phase with per-frame flip watch
    last=None; stable=0
    for i in range(120):
        obs = step(env, {}, 2)[0]
        if room()!='room_tundra_iceentrance':
            return {'start':(sx,sy),'end':pos(),'flips':flips,'status':'leave'}
        nc = colorcount(np.array(obs['screen']))
        if nc!=bc:
            flips.append(pos())
            bc=nc
        p=pos()
        if p==last:
            stable+=1
            if stable>=4: break
        else: stable=0
        last=p
    return {'start':(sx,sy),'end':pos(),'flips':flips,'status':'rest'}

def restore():
    """loop recovery from icehole back to iceentrance"""
    global obs
    for i in range(40):
        if room()!='room_tundra_icehole': break
        if pos()[0]>28: obs=step(env,{'left':True},8)[0]
        else: break
    for i in range(40):
        if room()!='room_tundra_icehole': break
        obs=step(env,{'up':True},10)[0]
    return room()=='room_tundra_iceentrance'

DIRS=['right','left','up','down']
start=time.time()
log(f'MAPSTART pos{pos()} room{room()}')
random.seed()
itercount=0
while time.time()-start < 3000:
    itercount+=1
    if battle():
        log('battle - fleeing')
        flee(); continue
    r=room()
    if r=='room_tundra_icehole':
        log(f'fell - restoring (flips so far {len(data["flips"])})')
        if not restore(): log('RESTORE FAIL'); break
        continue
    if r=='room_tundra_lesserdog':
        log('in lesserdog - returning east')
        for i in range(120):
            if room()!='room_tundra_lesserdog':break
            if battle():flee();break
            x2,y2=pos()
            keys={'right':True}
            if y2<126:keys['down']=True
            elif y2>136:keys['up']=True
            obs=step(env,keys,6)[0]
        continue
    if r!='room_tundra_iceentrance':
        log(f'unexpected room {r} - waiting')
        obs=step(env,{},10)[0]
        continue
    x,y=pos()
    # pick direction: least-used from this rounded node, randomized
    node=(round(x/8)*8, round(y/8)*8)
    counts=data['nodes'].get(str(node),{})
    weights=[1.0/(1+counts.get(d,0)) for d in DIRS]
    d=random.choices(DIRS,weights)[0]
    res=slide(d)
    counts[d]=counts.get(d,0)+1
    data['nodes'][str(node)]=counts
    res2={'start':list(res['start']),'end':list(res['end']),'dir':d,'flips':[list(f) for f in res['flips']],'status':res['status']}
    data['edges'].append(res2)
    for f in res['flips']:
        data['flips'].append(list(f))
    if itercount%10==0:
        savedata()
        log(f'it{itercount} node{node} end{res["end"]} flips{len(res["flips"])} totflips{len(data["flips"])} edges{len(data["edges"])}')
savedata()
log(f'MAPEND it{itercount} edges{len(data["edges"])} flips{len(data["flips"])}')
sys.exit(0)
