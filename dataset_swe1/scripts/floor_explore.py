# Trial-and-error explorer for ruins10's collapsing-tile lattice.
# Legitimate play: probes tiles, falls, climbs back, and remembers what it learned.
import sys,json,os,collections
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle

MAPFILE='runs/devin_swe1/floor_map.json'
X0,Y0=311,193  # measured safe lattice reference (0,0)
# relative lattice bounds; generous, but goal is east edge around x560
CMIN,CMAX=-2,7
RMIN,RMAX=-2,6
GOALC=6

env,obs=connect()
def clean(o):
    while o['state'].get('in_battle'):
        o,_,_=resolve_battle(env,o,verbose=False)
    return o
def st(): return obs['state']
def pos(): return (st().get('px'),st().get('py'),st().get('room_name'))
def xy(cell): return (X0+40*cell[0],Y0+40*cell[1])
def falling():
    y=st().get('py')
    return y is not None and y>430

def mv(d,h):
    global obs
    obs,*_=move(env,d,hold=h); obs=clean(obs); return st()

def gx(target,maxsteps=100):
    for _ in range(maxsteps):
        if falling() or st().get('room_name')!='room_ruins10': return False
        x=st().get('px')
        if x is None or abs(x-target)<=2: return True
        mv('right' if x<target else 'left',3)
    return True

def gy(target,maxsteps=100):
    for _ in range(maxsteps):
        if falling() or st().get('room_name')!='room_ruins10': return False
        y=st().get('py')
        if y is None or abs(y-target)<=2: return True
        mv('down' if y<target else 'up',3)
    return True

def goto_xy(tx,ty):
    # horizontal then vertical; caller uses this only within known-safe paths or for probes
    ok=gx(tx) and not falling()
    if ok: ok=gy(ty) and not falling()
    return ok

def recover():
    global obs
    # Let any ongoing fall finish, then use the measured west-shaft recovery route.
    for _ in range(20):
        if not falling(): break
        obs,*_=step(env,{},10); obs=clean(obs)
    # Coordinate-guided leaf maze route. This sequence tolerates starting on either shelf or bottom.
    for tx,ty in [(281,623),(281,551),(251,551),(251,521),(242,521),(242,491),(212,491),(212,482),(182,482)]:
        gx(tx,120); gy(ty,120)
    for k in range(9):
        mv('left',8)
        if st().get('py') and st()['py']<200: break
    # At top, move to the lattice reference column top row (0,-2).
    gx(X0,120); gy(Y0-80,120)
    return pos()

def load():
    if os.path.exists(MAPFILE):
        d=json.load(open(MAPFILE))
        return set(map(tuple,d.get('safe',[]))),set(map(tuple,d.get('trap',[]))),{tuple(map(tuple,k.split(','))):tuple(v) for k,v in d.get('parent',{}).items()}
    return {(0,-2),(0,-1),(0,0)},{(1,0)},{}
def savemap(safe,trap,parent,note=''):
    json.dump({'safe':sorted(map(list,safe)),'trap':sorted(map(list,trap)),'parent':{f'{k[0]},{k[1]}':list(v) for k,v in parent.items()},'note':note},open(MAPFILE,'w'),indent=1)

def bfs_path(safe,start,goal):
    q=collections.deque([start]); prev={start:None}
    while q:
        a=q.popleft()
        if a==goal:
            out=[]
            while a is not None: out.append(a); a=prev[a]
            return out[::-1]
        for dc,dr in [(1,0),(-1,0),(0,1),(0,-1)]:
            b=(a[0]+dc,a[1]+dr)
            if b in safe and b not in prev:
                prev[b]=a; q.append(b)
    return None

def navigate_cell(cell,safe):
    # assumes we are at lattice cell (0,-2) after recovery/entry; first align there
    start=(0,-2)
    goto_xy(*xy(start))
    path=bfs_path(safe,start,cell)
    if not path: return False
    for c in path[1:]:
        if not goto_xy(*xy(c)): return False
    return not falling()

safe,trap,parent=load()
# normalize current run by recovering to the lattice entrance.
print('initial',pos(),'safe',len(safe),'trap',len(trap))
print('recover0',recover())

probes=0
while probes<45:
    # choose the easternmost/frontier unknown neighbor of the safe network.
    candidates=[]
    for c in sorted(safe):
        for dc,dr,prio in [(1,0),0,(0,1),1,(0,-1),2,(-1,0),3] if False else []:
            pass
    # plain loop because Python syntax above is intentionally not used
    for cell in sorted(safe):
        for dc,dr,prio in [(1,0,0),(0,1,1),(0,-1,2),(-1,0,3)]:
            nb=(cell[0]+dc,cell[1]+dr)
            if not (CMIN<=nb[0]<=CMAX and RMIN<=nb[1]<=RMAX): continue
            if nb in safe or nb in trap: continue
            # prefer eastward progress, then cells near exit row 0/1; prefer expanding frontier cells
            score=(nb[0],-abs(nb[1]),cell[0],-prio)
            candidates.append((score,cell,nb))
    if not candidates:
        print('no candidates'); break
    candidates.sort(reverse=True)
    _,base,nb=candidates[0]
    if not navigate_cell(base,safe):
        print('navfail',base,pos()); break
    tx,ty=xy(nb)
    before=pos()
    # probe cardinally toward the neighbor center
    ok=gx(tx) if tx!=X0+40*base[0] else gy(ty)
    if ok and not falling():
        # align the other axis and confirm we're still up here
        if tx!=X0+40*base[0]: gy(ty)
        else: gx(tx)
    if falling() or st().get('room_name')!='room_ruins10':
        trap.add(nb); probes+=1
        print('TRAP',nb,'from',base,'before',before,'now',pos())
        savemap(safe,trap,parent,'last trap '+str(nb))
        print('recover',recover())
    else:
        safe.add(nb); parent[nb]=base; probes+=1
        print('SAFE',nb,'from',base,'pos',pos())
        savemap(safe,trap,parent,'last safe '+str(nb))
        # if east edge reached, attempt to continue right to the exit door
        if nb[0]>=GOALC:
            print('at east frontier',nb,pos())
            mv('right',30)
            print('exitprobe',pos())
            if st().get('room_name')!='room_ruins10': break
    if st().get('room_name')!='room_ruins10':
        print('roomchange',pos()); break
print('done probes',probes,'safe',sorted(safe),'trap',sorted(trap),'pos',pos())
savemap(safe,trap,parent,'end')
save(obs,'floor_explore_end')
