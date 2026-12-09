"""CLOSED-LOOP solver: scan exact states, solve remaining parity online from current
position using measured edges, execute ONE edge, rescan, repeat. Corrects all error
sources as they happen. Falls reset: avoid edges that ever fell."""
import sys, json, time, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state
from collections import Counter

LOG=open('runs/devin_swe1/xoxo_closedloop.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

E=json.load(open('runs/devin_swe1/xoxo_edges2.json'))
def norm12(p):return (round(p[0]/12)*12, round(p[1]/12)*12)
edgesraw={}
DEADLY=set()
for m in E['measurements']:
    if m['status']!='rest':
        DEADLY.add((norm12(m['start']),m['dir']));continue
    if not m.get('after'):continue
    node=norm12(m['start']);end=norm12(m['end'])
    if node==end:continue
    edgesraw.setdefault((node,m['dir']),[]).append(m)
EDGES={}
for key,ms in edgesraw.items():
    ends=Counter(norm12(m['end']) for m in ms)
    end=ends.most_common(1)[0][0]
    fc=Counter();tot=Counter()
    for m in ms:
        for i in range(12):
            b,a=m['before'][i],m['after'][i]
            if b in 'BRG' and a in 'BRG':
                tot[i]+=1
                if b!=a:fc[i]+=1
    flips=tuple(sorted(i for i in range(12) if tot[i]>0 and fc[i]>tot[i]*0.4))
    EDGES[key]=(end,flips)

def cnt_from_scan(st):
    """tile counts mod3 derived from scan colors: B=0,R=1,G=2,unknown=None"""
    cnt=[]
    for i in range(12):
        c=st.get(i,'?')
        cnt.append({'B':0,'R':1,'G':2}.get(c,None))
    return cnt

def search_steps(edges,startnode,cnt0,budget=4):
    """greedy random search for completion from current true counts. returns first step or None"""
    best=None
    random.seed()
    t0=time.time()
    while time.time()-t0<budget:
        node=startnode;cnt=[c if c is not None else 0 for c in cnt0];plan=[]
        for steps in range(120):
            if all(c%3==1 for c in cnt):
                return plan
            need=[(1-c)%3 for c in cnt]
            opts=[]
            for d in ['right','up','down','left']:
                key=(node,d)
                if key not in edges or key in DEADLY:continue
                end,flips=edges[key]
                sc=-0.1
                for t in flips:
                    if need[t]>0:sc+=2.0*need[t]
                    else:sc-=2.5
                opts.append((sc+random.random()*2,d,end,flips))
            if not opts:break
            opts.sort(reverse=True)
            sc,d,end,flips=opts[0]
            for t in flips:cnt[t]=(cnt[t]+1)%3
            plan.append((node,d,end))
            node=end
        unsat=sum(1 for c in cnt if c%3!=1)
        if best is None or unsat<best[0]:best=(unsat,plan[:])
    return best[1] if best and best[1] else None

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
