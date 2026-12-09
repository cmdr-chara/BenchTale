# waterfall2: Monster Kid walk-talk - go south along walkway to doorA x300,y880-920.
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
    return r not in ('room_water_waterfall2','room_battle') and r is not None

def main():
    drv.attach()
    log('wf2 start',pos())
    n=0;lastshot=0
    def shot():
        nonlocal n,lastshot
        p=pos()
        if p[0] is not None and time.time()-lastshot>2.5:
            n+=1;lastshot=time.time()
            try:drv.shot('runs/devin_swe1/wf2_%d_%d_%02d.png'%(p[0],p[1],n))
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
    t0=time.time();besty=0;lastprog=time.time()
    while time.time()-t0<420:
        if dead():log('DIED');return 1
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('dialogue') or drv.st().get('choicer'):
            drv.tap('z',0.25);time.sleep(0.15);continue
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
        p=pos()
        if p[0] is None:time.sleep(0.2);continue
        x,y=p
        if y>besty+4:
            besty=y;lastprog=time.time();log('south progress',p)
        if time.time()-lastprog>6:
            log('wf2 escape at',p)
            step(['right','down'],0.8);step(['down'],0.7);step(['left','down'],0.8);step(['down'],0.7)
            lastprog=time.time();continue
        # aim southeast toward door x300,y900
        if x<290:
            step(['right','down'],0.45)
        elif x>310:
            step(['left','down'],0.45)
        else:
            step(['down'],0.45)
        shot()
    log('wf2 end',pos())
    return 0
