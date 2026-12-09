# waterfall4: probe east past x323 wall - lanes + interact spam + MK wait.
import sys,time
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
    return r not in ('room_water_waterfall4','room_battle') and r is not None

def main():
    drv.attach()
    log('wf4 start',pos())
    n=0;lastshot=0
    def shot(tag=''):
        nonlocal n,lastshot
        p=pos()
        if p[0] is not None and time.time()-lastshot>2.0:
            n+=1;lastshot=time.time()
            try:drv.shot('runs/devin_swe1/wf4_%d_%d_%02d.png'%(p[0],p[1],n))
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
    def zap():
        for i in range(3):
            drv.tap('z',0.2);time.sleep(0.25)
    t0=time.time()
    # umbrella barrel blocks x164-230 at y~95-105: detour south first if west of it
    p0=pos()
    if p0[0] and p0[0]<245:
        log('barrel detour south from',p0)
        for tr in range(8):
            if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
            if battlecheck():rlib.fleeif();continue
            nav(150,142,tol=4,timeout=0.8,heal=False)
            pp=pos()
            if pp[0] and abs(pp[1]-142)<8:break
        for tr in range(10):
            if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
            if battlecheck():rlib.fleeif();continue
            nav(255,142,tol=4,timeout=0.8,heal=False)
            pp=pos()
            if pp[0] and pp[0]>248:break
        log('barrel detour end',pos())
    cycle=0
    while time.time()-t0<420:
        if dead():log('DIED');return 1
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('dialogue') or drv.st().get('choicer'):
            drv.tap('z',0.25);time.sleep(0.15);continue
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
        cycle+=1
        # sweep lanes from extreme to center, pushing east, then interact at wall
        lanes=[84,83,86,82,88,80,95,105,115,125,131,140,148]
        for ly in lanes:
            if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
            # get to lane y at x~300
            for tr in range(6):
                if battlecheck():rlib.fleeif();continue
                if drv.st().get('dialogue') or drv.st().get('choicer'):
                    drv.tap('z',0.25);time.sleep(0.15);continue
                if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
                nav(300,ly,tol=4,timeout=0.8,heal=False)
                pp=pos()
                if pp[0] and abs(pp[0]-300)<14 and abs(pp[1]-ly)<8:break
            # fine-position exactly on lane - trigger window is only a few px tall
            for ft in range(6):
                pp=pos()
                if not pp[0] or abs(pp[1]-ly)<2:break
                if pp[1]<ly:step(['down'],0.15)
                else:step(['up'],0.15)
            # diagonal corner assault: MK/trigger is NE of the wall - push NE then E then SE
            for dkeys in [['right','up'],['right'],['right','down'],['right']]:
                if step(dkeys,1.1)=='EXIT':log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
                pp=pos()
                if pp[0] and pp[0]>345:
                    log('PAST WALL via',dkeys,pp)
                    break
            # interact toward MK while facing NE-ish
            zap()
            pp=pos();log('lane',ly,'east end',pp)
            shot()
            if pp[0] and pp[0]>340:
                log('PAST WALL at lane',ly,pp)
            # interact spam while facing right at the wall
            if pp[0] and 300<=pp[0]<=340:
                diag(['right'],0.1)
                zap()
                m=drv.st().get('msg') or ''
                log('after zap msg',repr(m[-80:]))
                step(['right'],1.0)
        log('wf4 cycle',cycle,'done',pos())
    return 0
