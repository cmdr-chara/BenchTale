"""FINAL pipeline: solve from measured graph, reset room, execute plan, verify, go east.
Self-contained: solver + executor + completion. Logs everything."""
import sys, json, time, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np

LOG=open('runs/devin_swe1/xoxo_final.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

TILES=[(79,40),(79,60),(159,100),(159,120),(119,120),(119,140),(239,40),(119,60),(199,60),(199,140),(79,180),(239,180)]

def nkof(p):return (round(p[0]/6)*6,round(p[1]/6)*6)

def crossings(a,b):
    res=[]
    dx,dy=b[0]-a[0],b[1]-a[1]
    L=max(abs(dx),abs(dy),1)
    for i,t in enumerate(TILES):
        best=1e9
        for s in range(0,L+1,2):
            px=a[0]+dx*s/L;py=a[1]+dy*s/L
            best=min(best,((px-t[0])**2+(py-t[1])**2)**0.5)
        if best<11:res.append(i)
    return res

def build(G):
    edges={}
    for ns,dd in G['edges'].items():
        node=tuple(int(x) for x in ns.split(','))
        for d,e in dd.items():
            if e['status']=='rest':
                end=nkof(e['end'])
                if end!=node:edges[(node,d)]=end
    return edges

def search(edges,startnode,budget=30):
    random.seed()
    t0=time.time()
    best=None
    while time.time()-t0<budget:
        node=startnode;cnt=[0]*len(TILES);plan=[]
        for steps in range(150):
            if all(c%3==1 for c in cnt):
                return plan,node
            need=[(1-c)%3 for c in cnt]
            opts=[]
            for d in ['right','up','down','left']:
                end=edges.get((node,d))
                if end is None:continue
                cr=crossings(node,end)
                sc=-0.1
                for t in cr:
                    if need[t]>0:sc+=2.0*need[t]
                    else:sc-=2.5
                opts.append((sc+random.random()*3,d,end,cr))
            if not opts:break
            opts.sort(reverse=True)
            sc,d,end,cr=opts[0]
            for t in cr:cnt[t]=(cnt[t]+1)%3
            plan.append((node,d,end));node=end
        unsat=sum(1 for c in cnt if c%3!=1)
        if best is None or unsat<best[0]:best=(unsat,plan,node,cnt)
    return None,best

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def battle():return obs['state']['in_battle']
def cc():
    scr=np.array(obs['screen'])
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    return (int(((b==255)&(r==0)&(g==0)).sum()),
            int(((r>200)&(g<80)&(b<80)).sum()),
            int(((g>150)&(r<100)&(b<100)).sum()))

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
    return s,*settle()

def walk_to(tx,ty,tol=5,maxit=300):
    """free walking on snow with microsteps"""
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        keys={}
        if x<tx-2:keys['right']=True
        elif x>tx+2:keys['left']=True
        if y<ty-2:keys['down']=True
        elif y>ty+2:keys['up']=True
        if not keys:return True
        keys['x']=True
        obs=step(env,keys,3)[0]
        # settle any momentum
        for j in range(8):
            obs=step(env,{},2)[0]
            if room()!='room_tundra_iceentrance':return False
    return False

def exit_west():
    """walk west on snow strip to lesserdog for a room reset"""
    global obs
    for i in range(200):
        if room()!='room_tundra_iceentrance':return True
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

if __name__=='__main__':
    G=json.load(open('runs/devin_swe1/xoxo_graph2.json'))
    edges=build(G)
    log(f'FINAL: rest edges {len(edges)}')
    # candidate start nodes: any node - but prefer west-accessible low-x ones
    nodes=sorted({n for n,d in edges}|{e for e in edges.values()})
    log(f'nodes {len(nodes)}: {nodes[:50]}')
    # try solving from each plausible west-entry node
    starts=[n for n in nodes if n[0]<90]
    solution=None
    for st in starts:
        plan,endnode=search(edges,st,budget=8)
        if plan:
            solution=(st,plan,endnode)
            log(f'SOLUTION from {st}: {len(plan)} slides')
            break
    if not solution:
        log('NO SOLUTION FOUND from any start - need more measurement or better tiles')
        sys.exit(1)
    st,plan,endnode=solution
    for p in plan:log(f'  {p[0]} {p[1]} -> {p[2]}')
    json.dump({'start':st,'plan':[(list(a),b,list(c)) for a,b,c in plan]},open('runs/devin_swe1/xoxo_plan.json','w'))
    log('plan saved - execution phase not yet triggered in this run')
    sys.exit(0)
