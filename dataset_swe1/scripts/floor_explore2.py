import sys,json,os,collections
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
MAPFILE='runs/devin_swe1/floor_map2.json'
X0,Y0=311,193; CMIN,CMAX=-2,7; RMIN,RMAX=-2,6; GOALC=6
env,obs=connect()
def clean(o):
    while o['state'].get('in_battle'):
        o,_,_=resolve_battle(env,o,verbose=False)
    return o
def st(): return obs['state']
def pos(): return (st().get('px'),st().get('py'),st().get('room_name'))
def xy(c): return (X0+40*c[0],Y0+40*c[1])
def falling(): return (st().get('py') or 0)>430
def mv(d,h):
    global obs
    obs,*_=move(env,d,hold=h); obs=clean(obs); return st()
def gx(target,maxsteps=140):
    for _ in range(maxsteps):
        if falling() or st().get('room_name')!='room_ruins10': return False
        x=st().get('px')
        if x is None or abs(x-target)<=2: return True
        mv('right' if x<target else 'left',3)
    return True
def gy(target,maxsteps=140):
    for _ in range(maxsteps):
        if falling() or st().get('room_name')!='room_ruins10': return False
        y=st().get('py')
        if y is None or abs(y-target)<=2: return True
        mv('down' if y<target else 'up',3)
    return True
def gxy(c):
    x,y=xy(c); return gx(x) and gy(y) and not falling()
def recover():
    global obs
    # finish any fall
    for _ in range(25):
        if not falling(): break
        obs,*_=step(env,{},8); obs=clean(obs)
    y=st().get('py') or 0
    if y>485:
        # get to bottom corridor, then west to the big leaf staircase around x290
        for i in range(20):
            y=st().get('py') or 0
            if y>=585: break
            before=y; mv('down',5)
            if (st().get('py') or 0)==before: mv('right' if i%2 else 'left',5)
        gx(290)
        # climb the leaf staircase: mostly up, wiggling sideways whenever blocked
        lasty=None; stuck=0
        for i in range(120):
            y=st().get('py') or 999
            if y<=483: break
            before=y; mv('up',4)
            if (st().get('py') or 999)>=before:
                mv('left' if i%2 else 'right',4)
    # cross the shelf to the shaft mouth, then ride the shaft upward
    gx(182); gy(482)
    for k in range(9):
        mv('left',8)
        if st().get('py') and st()['py']<200: break
    gx(X0); gy(Y0-80)
    return pos()
def load():
    if os.path.exists(MAPFILE):
        d=json.load(open(MAPFILE)); return set(map(tuple,d['safe'])),set(map(tuple,d['trap']))
    return {(0,-2),(0,-1),(0,0)},{(1,0)}
def savemap(safe,trap,note):
    json.dump({'safe':sorted(map(list,safe)),'trap':sorted(map(list,trap)),'note':note},open(MAPFILE,'w'))
def bfs(safe,a,b):
    q=collections.deque([a]); prev={a:None}
    while q:
        z=q.popleft()
        if z==b:
            out=[]
            while z is not None: out.append(z); z=prev[z]
            return out[::-1]
        for dc,dr in [(1,0),(-1,0),(0,1),(0,-1)]:
            n=(z[0]+dc,z[1]+dr)
            if n in safe and n not in prev: prev[n]=z; q.append(n)

def navigate(cur,target,safe):
    path=bfs(safe,cur,target)
    if not path: return cur,False
    for c in path[1:]:
        if not gxy(c): return cur,False
    return target,True

safe,trap=load(); print('start',pos(),'safe',sorted(safe),'trap',sorted(trap),flush=True)
print('rec',recover(),flush=True); cur=(0,-2)
probes=0
while probes<60:
    cand=[]
    for cell in safe:
        for dc,dr,pri in [(1,0,0),(0,1,1),(0,-1),(-1,0,3)] if False else []: pass
    for cell in safe:
        for dc,dr,pri in [(1,0,0),(0,1,1),(0,-1,2),(-1,0,3)]:
            nb=(cell[0]+dc,cell[1]+dr)
            if nb in safe or nb in trap or nb[1]<0 or not(CMIN<=nb[0]<=CMAX and RMIN<=nb[1]<=RMAX): continue
            # eastward first, prefer central/exit rows, then shallowest cell
            score=(nb[0],-abs(nb[1]-1),cell[0],-pri)
            cand.append((score,cell,nb))
    if not cand: print('exhausted',flush=True); break
    cand.sort(reverse=True); _,base,nb=cand[0]
    cur,ok=navigate(cur,base,safe)
    if not ok: print('navfail',cur,base,pos(),flush=True); break
    tx,ty=xy(nb); before=pos()
    if tx!=xy(base)[0]: gx(tx)
    else: gy(ty)
    if falling():
        trap.add(nb); probes+=1; print('T',nb,'from',base,'at',pos(),flush=True); savemap(safe,trap,'T'+str(nb))
        print('rec',recover(),flush=True); cur=(0,-2)
    else:
        # ensure centered in the new safe tile
        gx(tx); gy(ty)
        safe.add(nb); probes+=1; cur=nb
        print('S',nb,'from',base,'at',pos(),flush=True); savemap(safe,trap,'S'+str(nb))
        if nb[0]>=GOALC and nb[1] in (0,1):
            mv('right',35); print('EXIT?',pos(),flush=True)
            if st().get('room_name')!='room_ruins10': break
print('END',probes,sorted(safe),sorted(trap),pos(),flush=True)
savemap(safe,trap,'end'); save(obs,'floor2_end')
