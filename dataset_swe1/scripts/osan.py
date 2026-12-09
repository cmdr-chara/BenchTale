# onionsan v7: full direction scan - west, north, diagonals - log everything densely.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,diag,dead

def battlecheck():
    s=drv.st()
    return s.get('in_battle') or s.get('room_name')=='room_battle'
def pos():return drv.pos()
def roomchg():
    r=drv.st().get('room_name')
    return r not in ('room_water_onionsan','room_battle') and r is not None

def main():
    drv.attach()
    log('osanv7 start',pos())
    def probe(keys,sec,tag):
        p0=pos()
        t0=time.time()
        best=None
        while time.time()-t0<sec:
            if dead():return 'DEAD'
            if battlecheck():rlib.fleeif();continue
            if roomchg():return 'EXIT'
            diag(keys,0.2)
            p=pos()
            if p[0] and (best is None or p!=best):
                best=p
        log('probe',tag,keys,p0,'->',pos())
        return pos()
    # dense direction matrix at spawn lane y103
    # first get to y103
    t0=time.time()
    while time.time()-t0<5:
        p=pos()
        if not p[0] or abs(p[1]-103)<5:break
        if battlecheck():rlib.fleeif();continue
        if p[1]<103:diag(['down'],0.2)
        else:diag(['up'],0.2)
    for keys,tag in [(['left'],'WEST'),(['up'],'NORTH'),(['left','up'],'NW'),
                     (['right','up'],'NE'),(['down'],'SOUTH-RET'),(['right','down'],'SE'),
                     (['left','down'],'SW'),(['right'],'EAST')]:
        r=probe(keys,2.5,tag)
        if r=='EXIT':log('EXITED during',tag);return 0
        # return toward spawn column if drifted
        p=pos()
        if p[0] and p[0]<70:
            log('WEST OPENED!',p);break
        if p[0] and p[0]>110:
            log('EAST OPENED!',p)
            # east march continues in main loop below
            break
    log('matrix done',pos())
    # if any direction opened, keep pushing east as default goal
    t1=time.time()
    while time.time()-t1<60:
        if dead():return 1
        if battlecheck():rlib.fleeif();continue
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
        st=drv.st()
        if st.get('dialogue') or st.get('choicer'):
            drv.tap('z',0.15);time.sleep(0.15);continue
        diag(['right'],0.3)
        time.sleep(0.1)
    log('osanv7 end',pos())
    return 0
