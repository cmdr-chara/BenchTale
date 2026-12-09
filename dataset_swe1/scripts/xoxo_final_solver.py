"""DEFINITIVE closed-loop XOXO solver.
Core loop: scan exact tile states -> pick edge that flips needed tiles without
damaging red ones (pure greedy, monotonic progress) -> navigate via no-flip
highways when local options exhausted -> execute one slide -> repeat.
Clean measured edges only; deadly edges never used. Falls reset, scan adapts.
"""
import sys, json, time, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state
from collections import Counter

LOG=open('runs/devin_swe1/xoxo_final_solver.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

# clean edges: node -> dir -> (end, flips)
data=json.load(open('runs/devin_swe1/xoxo_clean_edges.json'))
EDGES={}
for k,v in data.items():
    ns,d=k.split('|')
    node=tuple(int(x) for x in ns.split(','))
    EDGES.setdefault(node,{})[d]=(tuple(v['end']),tuple(v['flips']))
# deadly memory
E=json.load(open('runs/devin_swe1/xoxo_edges2.json'))
def norm12(p):return (round(p[0]/12)*12, round(p[1]/12)*12)
DEADLY=set()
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

def need_of(c):
    """how many more crossings needed: B=0->1, R=1->0(done), G=2->2"""
    return {'B':1,'R':0,'G':2}.get(c,None)

def find_node(p):
    """map exact position to nearest edge-graph node within tolerance"""
    best=None
    for node in EDGES:
        d=((node[0]-p[0])**2+(node[1]-p[1])**2)**0.5
        if best is None or d<best[1]:best=(node,d)
    if best and best[1]<=14:return best[0]
    return None

def bfs_to_productive(start,needs):
    """BFS over no-flip or harmless edges to nearest node with a productive edge. returns dir path"""
    from collections import deque
    q=deque([(start,[])]);seen={start}
    while q:
        node,path=q.popleft()
        for d,(end,flips) in EDGES.get(node,{}).items():
            if (node,d) in DEADLY:continue
            if len(path)>0 or True:
                # is this edge productive? flips needed tiles, no red damage
                dmg=any(needs.get(t)==0 for t in flips)
                gain=sum(needs.get(t,0) or 0 for t in flips)
                if gain>0 and not dmg and len(path)<6:
                    return path+[d]
                if end not in seen and len(path)<6:
                    seen.add(end)
                    q.append((end,path+[d]))
    return None

random.seed()
start=time.time()
log(f'FINALSTART pos{pos()} room{room()}')
iters=0
stall=0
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
    unk=sum(1 for i in range(12) if st.get(i) not in 'BRG')
    log(f'it{iters} pos{pos()} {states} R{reds}')
    if reds==12:
        log('ALL RED!!! going east')
        save(obs,'ALLRED')
        # push east inside field
        for d in ['right','right','right']:
            slide('right')
            if room()!='room_tundra_iceentrance':break
        save(obs,'eastpush')
        break
    if unk>5:
        log('  scan unreliable - small reposition')
        slide(random.choice(['up','down']))
        continue
    needs={i:need_of(st.get(i,'?')) for i in range(12)}
    p=pos()
    node=find_node(p)
    if node is None:
        log(f'  no node near {p} - random slide')
        slide(random.choice(['right','up','down','left']))
        continue
    # greedy: productive edge here?
    best=None
    for d,(end,flips) in EDGES.get(node,{}).items():
        if (node,d) in DEADLY:continue
        dmg=any(needs.get(t)==0 for t in flips)
        gain=sum(needs.get(t,0) or 0 for t in flips)
        sc=gain*2-(3 if dmg else 0)+random.random()
        if gain>0 and not dmg:
            if best is None or sc>best[0]:best=(sc,d,flips)
    if best:
        sc,d,flips=best
        log(f'  productive {d} flips{flips}')
        slide(d)
        stall=0
        continue
    # navigate toward productive node
    path=bfs_to_productive(node,needs)
    if path:
        d=path[0]
        log(f'  navigate {d} (path len{len(path)})')
        slide(d)
        stall=0
        continue
    # stuck: accept minimal damage move or random
    stall+=1
    log(f'  stall{stall} - damage move')
    cands=[]
    for d,(end,flips) in EDGES.get(node,{}).items():
        if (node,d) in DEADLY:continue
        gain=sum(needs.get(t,0) or 0 for t in flips)
        dmg=sum(1 for t in flips if needs.get(t)==0)
        cands.append((gain-dmg*2+random.random(),d))
    if cands:
        cands.sort(reverse=True)
        slide(cands[0][1])
    else:
        slide(random.choice(['right','up','down','left']))
    if stall>30:
        log('  deep stall - random walk')
        for _ in range(4):slide(random.choice(['right','up','down','left']))
        stall=0
log('FINALEND')
sys.exit(0)
