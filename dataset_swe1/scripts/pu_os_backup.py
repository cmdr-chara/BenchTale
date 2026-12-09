# preundyne: anti-bounce east march with z-mash through Undyne monologue.
import sys,time,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,diag,dead,nav

def battlecheck():
    s=drv.st()
    return s.get('in_battle') or s.get('room_name')=='room_battle'
def pos():return drv.pos()
def roomchg():
    r=drv.st().get('room_name')
    return r not in ('room_water_preundyne','room_battle') and r is not None

def main():
    drv.attach()
    log('pu start',pos())
    n=0;lastshot=0
    def shot():
        nonlocal n,lastshot
        p=pos()
        if p[0] is not None and time.time()-lastshot>3.0:
            n+=1;lastshot=time.time()
            try:drv.shot('runs/devin_swe1/pu_%d_%d_%02d.png'%(p[0],p[1],n))
            except Exception:pass
    def step(keys,sec):
        t0=time.time()
        while time.time()-t0<sec:
            if dead():return 'DEAD'
            if battlecheck():rlib.fleeif();continue
            st=drv.st()
            if st.get('dialogue') or st.get('choicer'):
                drv.tap('z',0.2);time.sleep(0.12);continue
            if roomchg():return 'EXIT'
            diag(keys,0.22);shot()
    # anti-bounce: hold east firmly for the first few seconds no matter what
    step(['right'],3.0)
    # SAVE DETOUR: sparkle at approx (235,48) - saving here skips the whole rewalk on death
    if not os.path.exists('runs/devin_swe1/pusaved.flag'):
        log('attempting save at sparkle')
        for tr in range(14):
            if battlecheck():rlib.fleeif();continue
            if roomchg():break
            nav(233,52,tol=4,timeout=0.8,heal=False)
            pp=pos()
            if pp[0] and abs(pp[0]-233)<10 and abs(pp[1]-52)<10:break
        shot()
        # interact: z to open save menu, LEFT then Z to choose SAVE (heart starts on RETURN)
        for zz in range(3):
            drv.tap('z',0.2);time.sleep(0.5)
        time.sleep(0.6)
        drv.tap('left',0.15);time.sleep(0.3)
        drv.tap('z',0.2);time.sleep(1.2)
        m=drv.st().get('msg') or ''
        log('save attempt msg',repr(m[-90:]))
        shot()
        # advance through confirmation text
        for zz in range(4):
            drv.tap('z',0.2);time.sleep(0.4)
        # CRITICAL: extra z-taps near the crystal RE-OPEN the save menu (interact=5/mv=0 freeze).
        # cancel out with x and step away east before resuming
        for xx in range(3):
            drv.tap('x',0.2);time.sleep(0.4)
        if 'saved' in m.lower() or 'File' in m:
            open('runs/devin_swe1/pusaved.flag','w').write('saved')
            log('PREUNDYNE SAVE COMPLETE')
        else:
            open('runs/devin_swe1/pusaved.flag','w').write('maybe')
            log('save uncertain - flagging anyway',repr(m[-90:]))
        shot()
    t0=time.time();bestx=0;lastprog=time.time()
    while time.time()-t0<480:
        if dead():log('DIED');return 1
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('dialogue') or drv.st().get('choicer'):
            drv.tap('z',0.2);time.sleep(0.12);continue
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
        p=pos()
        if p[0] is None:time.sleep(0.2);continue
        x,y=p
        if x>bestx+4:
            bestx=x;lastprog=time.time();log('pu east progress',p)
        if time.time()-lastprog>8:
            log('pu escape at',p)
            step(['right','up'],0.8);step(['right'],0.6);step(['right','down'],0.8)
            lastprog=time.time();continue
        step(['right'],0.4)
    log('pu end',pos())
    return 0
