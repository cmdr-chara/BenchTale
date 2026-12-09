# systematic: probe pier rows east at y510-625, then deep south exploration y640-800.
import sys,time,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,dead

def battlecheck():
    s=drv.st()
    return s.get('in_battle') or s.get('room_name')=='room_battle'
def pos():return drv.pos()
def roomchg():
    r=drv.st().get('room_name')
    return r not in ('room_water12','room_battle') and r is not None

def main():
    drv.attach()
    os.makedirs('runs/devin_swe1/map3',exist_ok=True)
    log('w12deep start',pos())
    n=0;lastshot=0
    def shot():
        nonlocal n,lastshot
        p=pos()
        if p[0] is not None and time.time()-lastshot>1.6:
            n+=1;lastshot=time.time()
            try:drv.shot('runs/devin_swe1/map3/D_%d_%d_%03d.png'%(p[0],p[1],n))
            except Exception:pass
    def step(keys,sec):
        t0=time.time()
        while time.time()-t0<sec:
            if dead():return 'DEAD'
            if battlecheck():rlib.fleeif();continue
            st=drv.st()
            if st.get('dialogue') or st.get('choicer'):
                drv.tap('z',0.25);time.sleep(0.15);continue
            if roomchg():return 'EXIT'
            diag(keys,0.22);shot()
    def gonav(x,y,tries=10):
        for i in range(tries):
            if dead() or roomchg():return
            if battlecheck():rlib.fleeif();continue
            if drv.st().get('dialogue'):drv.tap('z',0.25);continue
            nav(x,y,tol=4,timeout=0.9,heal=False)
            p=pos()
            if p[0] is not None and abs(p[0]-x)<7 and abs(p[1]-y)<7:return True
    # lobe entry first
    tstart=time.time()
    while time.time()-tstart<240:
        p=pos()
        if p[0] is None:time.sleep(0.2);continue
        if p[1] and p[1]>495:break
        if abs(p[0]-400)>14 or abs(p[1]-465)>14:
            if battlecheck():rlib.fleeif();continue
            gonav(400,465,3)
        else:
            if step(['right','down'],0.7)=='EXIT':return 0
    log('lobe phase done',pos())
    # 1) pier rows: for each y lane, get on pier x800 and push east, log max x
    for lane in (515,530,545,560,575,590,605,620):
        gonav(780,lane,6)
        p0=pos()
        step(['right'],2.5)
        p1=pos()
        log('pierrow',lane,'start',p0,'end',p1)
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
    # 2) deep south: descend west of channel then east along depth
    gonav(620,640,6)
    step(['down'],2.5)
    log('deep descent end',pos())
    for x in (680,740,800,860,920,1000,1100,1200):
        gonav(x,760,5)
        step(['right'],1.6)
        step(['right','down'],1.0)
        step(['right','up'],0.8)
        p=pos();log('deep east probe x',x,'at',p)
        if p[0] and p[0]>1000:log('DEEP EAST PROGRESS',p)
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
    log('w12deep end',pos())
    return 0
