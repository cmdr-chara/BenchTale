"""ONLINE exact-once solver: scan -> solve from live state -> execute ONE edge -> repeat.
Variance-proof: whatever happens, re-plan. Green tile or no-solution -> reset (free).
Ends: all-red -> east endgame probe."""
import sys, json, time, heapq, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state

LOG=open('runs/devin_swe1/xoxo_online.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

data=json.load(open('runs/devin_swe1/xoxo_clean_edges.json'))
EDGES={}
for k,v in data.items():
    ns,d=k.split('|')
    node=tuple(int(x) for x in ns.split(','))
    EDGES.setdefault(node,{})[d]=(tuple(v['end']),tuple(v['flips']),v['n'])
E=json.load(open('runs/devin_swe1/xoxo_edges2.json'))
def norm12(p):return (round(p[0]/12)*12, round(p[1]/12)*12)
DEADLY=set()
for m in E['measurements']:
    if m['status']!='rest':DEADLY.add((norm12(m['start']),m['dir']))

def cost(node,d,end,flips,n):
    c=10.0/max(1,n)
    if (node,d) in DEADLY:c+=1000
    if n<=1:c+=15
    if node[0]==156 and d=='down':c+=500
    if node[0] in (198,204) and d=='down' and end[1]>120:c+=500
    return c

def solve_online(startnode,startmask,forbidden):
    """exact-once for remaining blue tiles. forbidden=bitmask red/green/unknown tiles never cross.
    returns first edge (dir) of best solution or None"""
    target=(0xFFF & ~forbidden)|startmask  # all blue must flip; red already in mask
    pq=[(0,(startnode,startmask))]
    prev={(startnode,startmask):None}
    dist={(startnode,startmask):0}
    best=None
    while pq:
        cd,st=heapq.heappop(pq)
        if cd>dist.get(st,1e9):continue
        node,mask=st
        if (mask&0xFFF)==(0xFFF & ~0) and all(mask&(1<<t) for t in range(12) if not forbidden&(1<<t)):
            # reconstructed: check all non-forbidden tiles flipped
            pass
        if all((mask>>(t))&1 for t in range(12) if not ((forbidden>>t)&1)):
            # solution - reconstruct first move
            path=[]
            s=st
            while prev[s] is not None:
                s2,d=prev[s]
                path.append((s2[0],d,s[0]))
                s=s2
            path=list(reversed(path))
            return path,cd
        for d,(end,flips,n) in EDGES.get(node,{}).items():
            fm=0
            for t in flips:fm|=1<<t
            if fm&mask:continue
            if fm&forbidden:continue
            nm=mask|fm
            ns=(end,nm)
            nd=cd+cost(node,d,end,flips,n)
            if nd<dist.get(ns,1e9):
                dist[ns]=nd;prev[ns]=(st,d);heapq.heappush(pq,(nd,ns))
    return None,None

def nearest_node(p,tol=16):
    best=None
    for node in EDGES:
        d=((node[0]-p[0])**2+(node[1]-p[1])**2)**0.5
        if best is None or d<best[1]:best=(node,d)
    if best and best[1]<=tol:return best[0]
    return None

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
def scan():return scan_state(np.array(obs['screen']))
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
def walk_to(tx,ty,tol=4,maxit=400):
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        if battle():flee();return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dy)>=abs(dx) and abs(dy)>2:
            keys['down' if dy>0 else 'up']=True
        elif abs(dx)>2:
            keys['right' if dx>0 else 'left']=True
        if not keys:return True
        keys['x']=True
        obs=step(env,keys,4)[0]
        for j in range(4):
            obs=step(env,{},2)[0]
            if room()!='room_tundra_iceentrance':return False
    return False
def reset_board():
    if room()=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()=='room_tundra_lesserdog':reenter()
    return room()=='room_tundra_iceentrance'

log(f'ONLINESTART room{room()} pos{pos()}')
deadline=time.time()+3600
random.seed()
resets=0
moves=0
lastpos=None
stuckcount=0
while time.time()<deadline:
    if battle():flee();continue
    r=room()
    if r=='room_tundra_icehole':
        log('FELL - restore');restore();continue
    if r=='room_tundra_lesserdog':
        reenter();continue
    if r=='room_tundra_randoblock':
        # walk east along north lane y110-120, then south-east to exit
        x,y=pos()
        keys={'right':True,'x':True}
        if y<112:keys['down']=True
        elif y>122:keys['up']=True
        obs=step(env,keys,5)[0]
        for j in range(4):obs=step(env,{},2)[0]
        continue
    if r!='room_tundra_iceentrance':
        # unknown room - push east hopefully toward progress
        obs=step(env,{'right':True,'x':True},5)[0]
        for j in range(4):obs=step(env,{},2)[0]
        continue
    st=scan()
    ss=scanstr(st)
    p=pos()
    # classify tiles
    redmask=0;greenmask=0;bluemask=0;unkmask=0
    for i in range(12):
        c=st.get(i,'?')
        if c=='R':redmask|=1<<i
        elif c=='G':greenmask|=1<<i
        elif c=='B':bluemask|=1<<i
        else:unkmask|=1<<i
    nred=bin(redmask).count('1')
    if moves%5==0 or nred>=10:
        log(f'm{moves} pos{p} scan{ss} red{nred}')
    if greenmask:
        log(f'GREEN tile detected {ss} - RESET')
        save(obs,'greenreset')
        reset_board();resets+=1;moves=0;continue
    if nred+sum(1 for i in range(12) if redmask>>i&1)>=0 and bluemask==0 and greenmask==0 and redmask|unkmask==0xFFF and unkmask==0:
        pass
    if redmask==0xFFF:
        log('ALL RED CONFIRMED - endgame east probe')
        save(obs,'allred')
        for probe in range(40):
            p0=pos()
            obs=step(env,{'right':True,'x':True},5)[0]
            for j in range(5):obs=step(env,{},2)[0]
            pp=pos();rm=room()
            if rm!='room_tundra_iceentrance':
                log(f'ROOM CHANGE to {rm} at {pp} - PUZZLE COMPLETE!')
                save(obs,'roomchange')
                break
            if battle():flee()
            if probe%8==7:
                save(obs,f'endgame{probe}')
                log(f'  endgame{probe} pos{pp}')
        break
    node=nearest_node(p)
    if node is None:
        log('  off-lattice pos'+str(p)+' - repositioning')
        if p[0]<30 and p[1]>140:
            walk_to(17,119)
        else:
            slide(random.choice(['left','up','down']))
        continue
    forbidden=redmask|greenmask|unkmask
    startmask=redmask
    path,costv=solve_online(node,startmask,forbidden)
    if not path:
        stuckcount+=1
        log('  no-solution #'+str(stuckcount)+' node'+str(node)+' scan'+ss)
        if stuckcount>=3:
            log('  thrice stuck - RESET')
            reset_board();resets+=1;moves=0;stuckcount=0
        else:
            slide(random.choice(['left','up','down','right']))
        continue
    stuckcount=0
    a,d,c=path[0]
    e,stt=slide(d)
    moves+=1
    log('  mv'+str(moves)+' '+d+' '+str(p)+'->'+str(e)+' planlen'+str(len(path))+' cost'+str(round(costv)))
    if stt!='rest':
        log('  left/fell during slide')
        continue
log('ONLINEEND')
sys.exit(0)
