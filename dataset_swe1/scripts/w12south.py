# exploit the southern lobe: push east along y520-560 toward door_t x1260 y520-560.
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

def pushlog(keys,sec,tag):
    t0=time.time();best=None
    while time.time()-t0<sec:
        if dead():return
        if battlecheck():rlib.fleeif();continue
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 'EXIT'
        diag(keys,0.25)
        p=pos()
        if p[0] and (best is None or p[0]>best[0]):best=p
    log('push',tag,'end',pos(),'best',best)

def gonav(x,y,timeout=14):
    t0=time.time()
    while time.time()-t0<timeout:
        if dead():return
        if battlecheck():rlib.fleeif();continue
        if roomchg():return 'EXIT'
        nav(x,y,tol=4,timeout=1.0,heal=False)
        p=pos()
        if p[0] is not None and abs(p[0]-x)<6 and abs(p[1]-y)<6:return

def main():
    drv.attach()
    os.makedirs('runs/devin_swe1/map2',exist_ok=True)
    log('w12south start',pos())
    n=0;lastshot=0
    def shot():
        nonlocal n,lastshot
        p=pos()
        if p[0] is not None and time.time()-lastshot>1.5:
            n+=1;lastshot=time.time()
            try:drv.shot('runs/devin_swe1/map2/s_%d_%d_%03d.png'%(p[0],p[1],n))
            except Exception:pass
    # enter the lobe via the x400 slide
    gonav(400,460)
    log('at',pos(),'- sliding into lobe')
    pushlog(['right','down'],4.0,'enter-lobe')
    shot()
    # sweep east along southern lanes; after each push try to regain south lane
    for lane in (520,540,555,500,530,550):
        for x in (650,750,850,1000,1150,1255):
            r=gonav(x,lane,timeout=7)
            shot()
            if r=='EXIT':return 0
            pushlog(['right'],1.8,'lane%d-x%d'%(lane,x))
            shot()
            if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
            pushlog(['right','down'],1.2,'rd%d-%d'%(lane,x))
            shot()
            if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
            pushlog(['right','up'],1.2,'ru%d-%d'%(lane,x))
            shot()
            p=pos()
            if p[0] and p[0]>1000:
                log('DEEP EAST',p)
        # back to middle if stuck west
        gonav(500,530,timeout=8)
    log('w12south end',pos())
    return 0
