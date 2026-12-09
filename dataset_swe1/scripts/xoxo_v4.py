"""XOXO v4: scan-verified tile flipping, single-instance lock, crash resilient."""
import sys,time,os
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
import numpy as np
LOCK='runs/devin_swe1/xoxo.lock'
if os.path.exists(LOCK):
    print('lock exists - another solver running');sys.exit(1)
open(LOCK,'w').write(str(os.getpid()))
LOG=open('runs/devin_swe1/xoxo_v4.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)
try:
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
                    out.append((round(sx),round(sy)-11,name))
                    out.append((round(sx),round(sy)+11,name))
                else:
                    out.append((round(sx),round(sy),name))
        return out
    def navtoward(tx,ty,maxit=60):
        """short burst toward target. returns dist remaining"""
        for i in range(maxit):
            if room()!='room_tundra_iceentrance':return 999
            x,y=pos()
            dx,dy=tx-x,ty-y
            if abs(dx)<5 and abs(dy)<5:return 0
            keys={}
            if dx>3:keys['right']=True
            elif dx<-3:keys['left']=True
            if dy>3:keys['down']=True
            elif dy<-3:keys['up']=True
            if not keys:return 0
            xw(keys,3)
        return ((pos()[0]-tx)**2+(pos()[1]-ty)**2)**0.5

    start=time.time()
    if room()=='room_tundra_icehole':restore()
    log('START v4')
    best=0
    while time.time()-start<2700:
        if room()=='room_tundra_icehole':
            log('fell - tiles may have RESET')
            restore();continue
        if room()!='room_tundra_iceentrance':
            if obs['state'].get('in_battle'):
                for _ in range(40):
                    obs,*_=step(env,{'right':True},2)
                    obs,*_=step(env,{'z':True},2)
                    if not obs['state'].get('in_battle'):break
            continue
        tiles=scan()
        if tiles is None:continue
        reds=[t for t in tiles if t[2]=='red']
        nonred=[t for t in tiles if t[2]!='red']
        if len(reds)>best:
            best=len(reds);log(f'PROGRESS red{best}/{len(tiles)}');save(obs,f'v4red{best}')
        if len(tiles)>=11 and not nonred:
            log('ALL RED!!!')
            save(obs,'ALL_RED')
            for i in range(100):
                x,y=pos()
                if room()!='room_tundra_iceentrance':break
                if x>295:break
                keys={'right':True}
                if y<91:keys['down']=True
                elif y>97:keys['up']=True
                xw(keys,4)
            log(f'trigger push end {pos()} {room()}')
            save(obs,'trigger_end')
            break
        if not nonred:
            log('scan shows all red but few tiles - rescanning');continue
        px,py=pos()
        nonred.sort(key=lambda t:(t[0]-px)**2+(t[1]-py)**2)
        tx,ty,tc=nonred[0]
        need=1 if tc=='blue' else 2
        # cross horizontally: position west then cross need times
        log(f'adj ({tx},{ty},{tc}) need{need}')
        d=navtoward(tx-13,ty)
        if d!=0:
            log('approach imperfect');continue
        for n in range(need):
            dirn='right' if n%2==0 else 'left'
            tgt=tx+13 if n%2==0 else tx-13
            for i in range(25):
                if room()!='room_tundra_iceentrance':break
                x,y=pos()
                if (dirn=='right' and x>=tgt) or (dirn=='left' and x<=tgt):break
                keys={dirn:True}
                if y<ty-2:keys['down']=True
                elif y>ty+2:keys['up']=True
                xw(keys,3)
        # verify by scan
        tiles2=scan()
        if tiles2:
            near=[t for t in tiles2 if abs(t[0]-tx)<10 and abs(t[1]-ty)<10]
            if near:log(f'verify near target: {near}')
    log('END')
finally:
    try:os.remove(LOCK)
    except:pass
    sys.exit(0)
