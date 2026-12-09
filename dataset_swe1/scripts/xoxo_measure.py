"""Systematic slide-graph measurement: BFS-to-frontier exploration.
Nodes = rounded rest positions. Edges = deterministic slide outcomes.
Deadly edges (falls/exits) marked and never retried. All state persisted."""
import sys, json, os, time, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np

LOG=open('runs/devin_swe1/xoxo_measure.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

DATA='runs/devin_swe1/xoxo_graph2.json'
G=json.load(open(DATA)) if os.path.exists(DATA) else {'edges':{},'deadly':[]}
def saveg():json.dump(G,open(DATA,'w'))

def nk(p):return f"{round(p[0]/6)*6},{round(p[1]/6)*6}"
def unnk(s):return tuple(int(x) for x in s.split(','))

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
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
    s=pos()
    obs=step(env,{d:True},12)[0]
    e,st=settle()
    return s,e,st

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

def getedge(node,d):
    return G['edges'].get(node,{}).get(d)

def setedge(node,d,end,status):
    G['edges'].setdefault(node,{})[d]={'end':end,'status':status}
    if status=='leave' and [node,d] not in G['deadly'] and list(end)!=[0,0]:
        pass
    saveg()

def frontier_dirs(node):
    """unexplored directions at a node"""
    ed=G['edges'].get(node,{})
    return [d for d in ['right','up','down','left'] if d not in ed]

def bfs_path(start,target_dirs_only=True):
    """BFS over rest-edges to nearest node with unexplored dirs. returns list of dirs or None"""
    from collections import deque
    q=deque([(start,[])])
    seen={start}
    while q:
        node,path=q.popleft()
        if path and frontier_dirs(node):
            return path,node
        for d in ['right','up','down','left']:
            e=G['edges'].get(node,{}).get(d)
            if e and e['status']=='rest':
                en=nk(e['end'])
                if en not in seen:
                    seen.add(en)
                    q.append((en,path+[d]))
    return None,None

random.seed()
start=time.time()
log(f'MEASURESTART pos{pos()} room{room()}')
iters=0
while time.time()-start<2700:
    iters+=1
    if battle():log('flee');flee();continue
    r=room()
    if r=='room_tundra_icehole':restore();continue
    if r=='room_tundra_lesserdog':reenter();continue
    if r!='room_tundra_iceentrance':
        obs=step(env,{},10)[0];continue
    node=nk(pos())
    fd=frontier_dirs(node)
    if fd:
        d=random.choice(fd)
        s,e,st=slide(d)
        setedge(node,d,list(e) if st=='rest' else [0,0],st)
        if st!='rest':
            G['deadly'].append([node,d])
            log(f'deadly {node} {d}')
        else:
            log(f'edge {node} {d} -> {e}')
        continue
    # navigate to frontier
    path,tgt=bfs_path(node)
    if path is None:
        log('GRAPH COMPLETE - no frontier')
        break
    # execute first step of path
    d=path[0]
    s,e,st=slide(d)
    # verify arrival matches recorded edge
    if st!='rest':
        log(f'path traversal fell at {node} {d} - edge data wrong? marking deadly')
        G['deadly'].append([node,d])
        G['edges'][node][d]={'end':[0,0],'status':'leave'}
        saveg()
    if iters%20==0:
        nedges=sum(len(dd) for dd in G['edges'].values())
        log(f'it{iters} nodes{len(G["edges"])} edges{nedges} pos{pos()}')
saveg()
nedges=sum(len(dd) for dd in G['edges'].values())
rest=sum(1 for nd in G['edges'].values() for e in nd.values() if e['status']=='rest')
log(f'MEASUREEND nodes{len(G["edges"])} edges{nedges} rest{rest}')
sys.exit(0)
