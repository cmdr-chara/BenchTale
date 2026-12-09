# single decisive experiment: enter southern lobe via x400 slide, then push east.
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
    os.makedirs('runs/devin_swe1/map2',exist_ok=True)
    log('w12lobe start',pos())
    n=0;lastshot=0
    def shot(tag=''):
        nonlocal n,lastshot
        p=pos()
        if p[0] is not None and time.time()-lastshot>1.2:
            n+=1;lastshot=time.time()
            try:drv.shot('runs/devin_swe1/map2/L_%d_%d_%03d.png'%(p[0],p[1],n))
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
    tstart=time.time()
    while time.time()-tstart<500:
        if dead():log('DIED');return 1
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('dialogue') or drv.st().get('choicer'):
            drv.tap('z',0.25);time.sleep(0.15);continue
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
        p=pos()
        if p[0] is None:time.sleep(0.2);continue
        x,y=p
        if y<495:
            # not in lobe: get to (400,465) then slide right+down
            if abs(x-400)>14 or abs(y-465)>14:
                nav(400,465,tol=5,timeout=0.9,heal=False)
            else:
                r=step(['right','down'],0.7)
                if r:log('enter-lobe result',r,pos());return 0 if r=='EXIT' else 1
        else:
            log('IN LOBE',pos())
            break
    # in lobe: push east persistently; log positions
    t0=time.time();best=0;prog=0;lastprog=time.time()
    while time.time()-t0<300:
        if dead():log('DIED');return 1
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('dialogue') or drv.st().get('choicer'):
            drv.tap('z',0.25);time.sleep(0.15);continue
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
        p=pos()
        if p[0] is None:time.sleep(0.2);continue
        x,y=p
        if x+y>prog+4:
            prog=x+y;lastprog=time.time()
        if x>best+3:
            best=x;log('lobe east progress',p)
        if time.time()-lastprog>7:
            log('corner escape at',p)
            step(['left'],0.9);step(['down'],1.4);step(['left'],0.5);step(['down'],1.0)
            step(['right','down'],1.0)
            lastprog=time.time()
        if y<500:
            r=step(['right','down'],0.5)  # fell out north - re-enter
        elif y>760:
            r=step(['right','up'],0.4)
        else:
            r=step(['right','down'],0.45)  # shore slopes southeast - slide along it
        shot()
        if r=='EXIT':log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
        if time.time()-t0>25 and best<600:
            # stuck near entrance: try deeper south then east
            step(['down'],1.0);step(['right','down'],1.2)
    log('w12lobe end best x',best,pos())
    return 0
