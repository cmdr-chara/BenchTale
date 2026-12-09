"""Scan-guided reactive XOXO solver. At each rest: scan tiles, evaluate direction slides
by predicted tile-flip benefit using measured edge endpoints, pick best, execute.
Hole avoidance via deadly-edge memory + holes.json proximity. Falls reset progress -
conservative play mandatory."""
import sys, json, os, time, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state

LOG=open('runs/devin_swe1/xoxo_greedy.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

TILES=[(79,40),(79,60),(159,100),(159,120),(119,120),(119,140),(239,40),(119,60),(199,60),(199,140),(79,180),(239,180)]
HOLES=[tuple(h) for h in json.load(open('runs/devin_swe1/holes.json'))]
DEADLY=set()
if os.path.exists('runs/devin_swe1/xoxo_graph2.json'):
    G=json.load(open('runs/devin_swe1/xoxo_graph2.json'))
    for ns,dd in G['edges'].items():
        for d,e in dd.items():
            if e['status']!='rest':DEADLY.add((ns,d))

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

def scan():
    return scan_state(np.array(obs['screen']))

def crossings(a,b,radius=10):
    res=[]
    dx,dy=b[0]-a[0],b[1]-a[1]
    L=max(abs(dx),abs(dy),1)
    for i,t in enumerate(TILES):
        best=1e9
        for s in range(0,L+1,2):
            px=a[0]+dx*s/L;py=a[1]+dy*s/L
            best=min(best,((px-t[0])**2+(py-t[1])**2)**0.5)
        if best<radius:res.append(i)
    return res

def predict_end(p,d):
    """predict slide end using lane geometry heuristics - crude: assume slides go far.
    we don't know - return None to use probe-based scoring instead"""
    return None

def hole_risk(p,d):
    """risk of sliding direction d from p: holes in that direction nearby"""
    x,y=p
    risk=0
    for hx,hy in HOLES:
        if d=='right' and hx>x and abs(hy-y)<20 and hx-x<120:risk+=1
        if d=='left' and hx<x and abs(hy-y)<20 and x-hx<120:risk+=1
        if d=='down' and hy>y and abs(hx-x)<20 and hy-y<120:risk+=1
        if d=='up' and hy<y and abs(hx-x)<20 and y-hy<120:risk+=1
    return risk

random.seed()
start=time.time()
log(f'GREEDYSTART pos{pos()} room{room()}')
iters=0
last_positions=[]
while time.time()-start<2400:
    iters+=1
    if battle():log('flee');flee();continue
    r=room()
    if r=='room_tundra_icehole':
        log('FELL - progress lost, restoring')
        restore();continue
    if r=='room_tundra_lesserdog':reenter();continue
    if r!='room_tundra_iceentrance':
        obs=step(env,{},10)[0];continue
    st=scan()
    states=''.join(st.get(i,'?') for i in range(12))
    redcount=sum(1 for i in range(12) if st.get(i)=='R')
    log(f'it{iters} pos{pos()} tiles {states} red{redcount}')
    if redcount>=11:
        log('ALL OR NEARLY ALL RED - checking completion')
        save(obs,'nearlyred')
    # evaluate directions: probe scoring using holes + tile geometry is impossible without
    # knowing slide distance - use empirical: slide and measure. greedy on scan after the fact.
    # simplest reactive policy: choose direction that historically gives flips, avoid deadly.
    node=f"{round(pos()[0]/6)*6},{round(pos()[1]/6)*6}"
    cands=[]
    for d in ['right','up','down','left']:
        if (node,d) in DEADLY:continue
        hr=hole_risk(pos(),d)
        cands.append((d,hr))
    if not cands:
        log('no safe direction - random')
        d=random.choice(['right','up','down','left'])
    else:
        cands.sort(key=lambda c:c[1])
        safe=[c[0] for c in cands if c[1]==cands[0][1]]
        # anti-stall: avoid immediate reversal loops by preferring unvisited directions
        d=random.choice(safe)
    s,e,st2=slide(d)
    if st2!='rest':
        DEADLY.add((node,d))
        log(f'new deadly {node} {d}')
    # scan difference for learning (logged only)
    if iters%5==0:
        st3=scan()
        states3=''.join(st3.get(i,'?') for i in range(12))
        red3=sum(1 for i in range(12) if st3.get(i)=='R')
        log(f'  post-scan {states3} red{red3}')
        if red3==12:
            log('ALL RED!!! heading east')
            save(obs,'ALLRED')
            break
log('GREEDYEND')
sys.exit(0)
