"""XOXO solver v3: precision tile adjustment with tile-avoiding navigation."""
import sys,time,json
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
import numpy as np
LOG=open('runs/devin_swe1/xoxo_v3.log','a')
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

def scan():
    """scan tiles -> dict color->positions in state coords. calibrated by purple shirt"""
    scr=np.array(obs['screen'])
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    pm=(r>110)&(b>110)&(g<110)&(r>g+50)&(b>g+50)
    fy,fx=np.nonzero(pm)
    if len(fx)<4:return None
    pcx,pcy=fx.mean(),fy.mean()
    px,py=pos()
    ax=pcx-2*px;by=pcy-2*py
    out=[]
    for name,mask in [('blue',(b>180)&(r<100)&(g<100)),('red',(r>180)&(b<100)&(g<100)),('green',(g>150)&(r<120)&(b<120)&(g>r+60))]:
        ys,xs=np.nonzero(mask)
        pts=set(zip(xs.tolist(),ys.tolist()))
        cl=[]
        while pts:
            x0,y0=pts.pop()
            stack=[(x0,y0)];cx=[];cy=[]
            while stack:
                x1,y1=stack.pop()
                cx.append(x1);cy.append(y1)
                near=[p for p in pts if abs(p[0]-x1)<22 and abs(p[1]-y1)<22]
                for p in near:
                    pts.discard(p);stack.append(p)
            if len(cx)>30:cl.append((sum(cx)/len(cx),sum(cy)/len(cy),len(cx)))
        for cx,cy,cnt in cl:
            sx=(cx-ax)/2;sy=(cy-by)/2
            if cnt>1000:
                # vertical pair - split into two
                tilesplit=[(sx,sy-11),(sx,sy+11)]
                for tx,ty in tilesplit:out.append((round(tx),round(ty),name))
            else:
                out.append((round(sx),round(sy),name))
    return out

def nav(tx,ty,avoid=[],maxit=250):
    """navigate to target avoiding tiles (list of (x,y)). simple detour logic."""
    for i in range(maxit):
        if room()!='room_tundra_iceentrance':return False
        x,y=pos()
        dx,dy=tx-x,ty-y
        if abs(dx)<6 and abs(dy)<6:return True
        keys={}
        if dx>3:keys['right']=True
        elif dx<-3:keys['left']=True
        if dy>3:keys['down']=True
        elif dy<-3:keys['up']=True
        if not keys:return True
        # avoidance: if a non-target tile within 14px ahead, sidestep perpendicular
        for ax_,ay_ in avoid:
            dd=((ax_-x)**2+(ay_-y)**2)**0.5
            if dd<16:
                # sidestep: move perpendicular to tile direction
                if abs(ax_-x)<abs(ay_-y):
                    keys={'left':True} if ax_>x else {'right':True}
                else:
                    keys={'up':True} if ay_>y else {'down':True}
                break
        xw(keys,3)
    return False

def microcross_h(tx,ty,ntimes):
    """cross tile horizontally ntimes (alternating direction), affecting only it"""
    # start west of tile
    ok=nav(tx-13,ty)
    if not ok:return False
    for n in range(ntimes):
        direction='right' if n%2==0 else 'left'
        target=tx+13 if n%2==0 else tx-13
        for i in range(20):
            if room()!='room_tundra_iceentrance':return False
            x,y=pos()
            if (direction=='right' and x>=target) or (direction=='left' and x<=target):break
            keys={direction:True}
            # strict lane hold
            if y<ty-2:keys['down']=True
            elif y>ty+2:keys['up']=True
            xw(keys,3)
    return True

start=time.time()
if room()=='room_tundra_icehole':restore()
log('START v3')
bestred=0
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
    tiles=scan()
    if tiles is None:
        time.sleep(0.3);continue
    reds=[t for t in tiles if t[2]=='red']
    nonred=[t for t in tiles if t[2]!='red']
    if len(reds)>bestred:
        bestred=len(reds);log(f'PROGRESS red{bestred}/{len(tiles)}');save(obs,f'red{bestred}')
    log(f'scan: red{len(reds)} total{len(tiles)} nonred{sorted([(t[0],t[1],t[2][0]) for t in nonred])}')
    if len(tiles)>=11 and not nonred:
        log('ALL RED!!!')
        save(obs,'ALL_RED')
        # head east to completion trigger along gap lane y91-96
        for i in range(100):
            x,y=pos()
            if room()!='room_tundra_iceentrance':break
            if x>295:break
            keys={'right':True}
            if y<91:keys['down']=True
            elif y>97:keys['up']=True
            xw(keys,4)
        log(f'east trigger end {pos()} {room()}')
        save(obs,'trigger_end')
        break
    # pick nearest nonred
    px,py=pos()
    nonred.sort(key=lambda t:(t[0]-px)**2+(t[1]-py)**2)
    tx,ty,tc=nonred[0]
    need=1 if tc=='blue' else 2
    others=[(t[0],t[1]) for t in tiles if not(abs(t[0]-tx)<4 and abs(t[1]-ty)<4)]
    log(f'adjusting ({tx},{ty},{tc}) need{need}')
    # navigate to west of tile avoiding others
    ok=nav(tx-13,ty,avoid=others)
    if ok:
        microcross_h(tx,ty,need)
    save(obs,'v3cur')
log('END')
sys.exit(0)
