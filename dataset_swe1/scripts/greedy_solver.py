"""Greedy XOXO solver: slide in directions that increase red count, tabu memory, long runtime."""
import sys,time,json,random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
import numpy as np
LOG=open('runs/devin_swe1/greedy.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def pos():return obs['state'].get('px'),obs['state'].get('py')
def room():return obs['state'].get('room_name')
def xw(keys,frames,st=1):
    global obs
    k=dict(keys);k['x']=True
    obs,*_=step(env,k,frames)
    for j in range(st):
        obs,*_=step(env,{},2)
    return pos()
def restore():
    for i in range(30):
        if room()!='room_tundra_icehole':break
        if pos()[0]<=28:xw({'up':True},10)
        else:xw({'left':True},10)
    for i in range(25):
        if room()!='room_tundra_icehole':break
        xw({'up':True},12)
    return room()=='room_tundra_iceentrance'
def slide(direction):
    global obs
    obs,*_=step(env,direction,20)
    stable=0;last=pos()
    for i in range(50):
        obs,*_=step(env,{},3)
        p=pos()
        if room()!='room_tundra_iceentrance':return p,True
        if abs(p[0]-last[0])<2 and abs(p[1]-last[1])<2:
            stable+=1
            if stable>=3:break
        else:stable=0
        last=p
    return pos(),False
def scan_tiles():
    """tile states by position: returns dict poskey->color using player-anchor calibration"""
    scr=np.array(obs['screen'])
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    pm=(r>110)&(b>110)&(g<110)&(r>g+50)&(b>g+50)
    fy,fx=np.nonzero(pm)
    if len(fx)<4:return None
    pcx,pcy=fx.mean(),fy.mean()
    px,py=pos()
    ax=pcx-2*px;by=pcy-2*py
    out={}
    for name,mask in [('blue',(b>180)&(r<100)&(g<100)),('red',(r>180)&(b<100)&(g<100)),('green',(g>150)&(r<120)&(b<120)&(g>r+60))]:
        ys,xs=np.nonzero(mask)
        pts=set(zip(xs.tolist(),ys.tolist()))
        while pts:
            x0,y0=pts.pop()
            stack=[(x0,y0)];cx=[];cy=[]
            while stack:
                x1,y1=stack.pop()
                cx.append(x1);cy.append(y1)
                near=[p for p in pts if abs(p[0]-x1)<22 and abs(p[1]-y1)<22]
                for p in near:
                    pts.discard(p);stack.append(p)
            if len(cx)>30:
                sx=(sum(cx)/len(cx)-ax)/2;sy=(sum(cy)/len(cy)-by)/2
                out[(round(sx/10)*10,round(sy/10)*10)]=name
    return out
def score(tiles):
    if tiles is None:return -999
    s=0
    for c in tiles.values():
        if c=='red':s+=3
        elif c=='green':s+=1
    return s
start=time.time()
if room()=='room_tundra_icehole':restore()
log('START greedy')
best_score=-999
no_improve=0
history=[]
while time.time()-start<2700:
    if room()=='room_tundra_icehole':
        log('fell');restore();continue
    if room()!='room_tundra_iceentrance':
        if obs['state'].get('in_battle'):
            for _ in range(40):
                obs,*_=step(env,{'right':True},2)
                obs,*_=step(env,{'z':True},2)
                if not obs['state'].get('in_battle'):break
        continue
    tiles=scan_tiles()
    if tiles is None:continue
    sc=score(tiles)
    redc=list(tiles.values()).count('red')
    if sc>best_score:
        best_score=sc;log(f'new best score{sc} red{redc}/{len(tiles)}');save(obs,f'greedy_best{sc}')
        no_improve=0
    if redc>=11 and len(tiles)>=11:
        log('NEAR/ALL RED - checking');save(obs,'greedy_allred')
    # choose direction: weight toward unexplored, with randomness
    dirs=[{'right':True},{'left':True},{'up':True},{'down':True}]
    d=random.choice(dirs) if no_improve>3 or random.random()<0.4 else random.choice(dirs)
    p0=pos()
    endp,fell=slide(d)
    if fell:
        log('slide fell')
        continue
    tiles2=scan_tiles()
    sc2=score(tiles2) if tiles2 else sc
    history.append((str(d),sc,sc2))
    if sc2<=sc:no_improve+=1
    else:no_improve=0
    if len(history)%20==0:
        log(f'iter{len(history)} score{sc2} best{best_score} red{list(tiles2.values()).count("red") if tiles2 else "?"}')
json.dump(history,open('runs/devin_swe1/greedy_hist.json','w'))
log('END')
sys.exit(0)
