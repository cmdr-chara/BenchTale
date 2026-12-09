"""XOXO ice puzzle - comprehensive automaton.
Phase EXPLORE: measure slide graph empirically (start,dir,end), avoiding holes when known.
Phase SOLVE+EXEC: offline search over learned graph for crossing sequence, execute in game.
Tiles hardcoded from visual analysis. Virtual flip tracking geometric.
"""
import sys, json, os, time, random, math
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np

LOG=open('runs/devin_swe1/xoxo_auto.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

TILES=[(77,40),(77,60),(118,56),(198,54),(238,38),(157,97),(157,117),(117,120),(117,137),(197,137),(77,179),(238,179)]
HOLES=set(tuple(h) for h in json.load(open('runs/devin_swe1/holes.json')))
DATA='runs/devin_swe1/xoxo_graph.json'
G=json.load(open(DATA)) if os.path.exists(DATA) else {'edges':{},'holes':[]}
for h in HOLES:
    if list(h) not in G['holes']: G['holes'].append(list(h))
def saveg(): json.dump(G,open(DATA,'w'))

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def pos():return obs['state'].get('px'),obs['state'].get('py')
def room():return obs['state'].get('room_name')
def battle():return obs['state'].get('in_battle')
def counts():
    scr=np.array(obs['screen'])
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    blue=int(((b==255)&(r==0)&(g==0)).sum())
    red=int(((r>200)&(g<80)&(b<80)).sum())
    green=int(((g>150)&(r<100)&(b<100)).sum())
    return blue,red,green

def flee():
    global obs
    for _ in range(80):
        if not battle():return True
        obs=step(env,{'right':True},2)[0]
        obs=step(env,{'z':True},2)[0]
    return not battle()

def settle(maxpoll=60):
    global obs
    pm=None
    for j in range(maxpoll):
        obs=step(env,{},3)[0]
        p=pos()
        if room()!='room_tundra_iceentrance':return p,'leave'
        if p==pm:return p,'rest'
        pm=p
    return pos(),'timeout'

def slide(d):
    """commit to a slide in direction d. returns start,end,status"""
    global obs
    s=pos()
    obs=step(env,{d:True},10)[0]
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

def reenter_from_lesserdog():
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

def nkey(p):return str((round(p[0]/6)*6,round(p[1]/6)*6))

def hole_near(p,rad=13):
    for h in G['holes']:
        if abs(h[0]-p[0])<rad and abs(h[1]-p[1])<rad:return True
    return False

random.seed()
mode='explore'
start=time.time()
log(f'AUTOSTART pos{pos()} room{room()}')
iters=0
while time.time()-start<2700:
    iters+=1
    if battle():
        log('battle flee');flee();continue
    r=room()
    if r=='room_tundra_icehole':
        px,py=pos()
        log(f'fell at icehole{pos()}')
        restore();continue
    if r=='room_tundra_lesserdog':
        reenter_from_lesserdog();continue
    if r!='room_tundra_iceentrance':
        obs=step(env,{},10)[0];continue
    x,y=pos()
    node=nkey((x,y))
    edges=G['edges'].setdefault(node,{})
    # pick direction: least explored; avoid repeating immediate failures
    ds=['right','up','down','left']
    weights=[]
    for d in ds:
        c=len(edges.get(d,[]))
        weights.append(1.0/(1+c))
    if sum(weights)==0:weights=[1]*4
    d=random.choices(ds,weights)[0]
    s,e,st=slide(d)
    rec={'start':list(s),'end':list(e),'status':st}
    edges.setdefault(d,[]).append(rec)
    # if fell, record hole estimate at midpoint of last travel
    if st=='leave' and room()=='room_tundra_icehole':
        hx,hy=round((s[0]+e[0])/2/10)*10,round((s[1]+e[1])/2/10)*10
        # better: hole at END position before transition - but end is icehole coords; use start+dirdelta
        log(f'fell during slide from {s} dir {d}')
    if iters%15==0:
        saveg()
        nedges=sum(len(dd) for nd in G['edges'].values() for dd in nd.values())
        log(f'it{iters} nodes{len(G["edges"])} edges{nedges} pos{pos()} counts{counts()}')
saveg()
nedges=sum(len(dd) for nd in G['edges'].values() for dd in nd.values())
log(f'EXPLOREEND nodes{len(G["edges"])} edges{nedges}')
sys.exit(0)
