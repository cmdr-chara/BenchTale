# water12 route experiment: stop probing the side of the waterfall; go upstream/north first.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,dead

def battlecheck():
    return drv.st().get('in_battle') or drv.st().get('room_name')=='room_battle'

def safe_nav(x,y,timeout=12):
    t0=time.time()
    while time.time()-t0<timeout:
        if dead():return None
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('room_name')!='room_water12':return drv.pos()
        r=nav(x,y,tol=4,timeout=1.2,heal=False)
        p=drv.pos()
        if p[0] is not None and abs(p[0]-x)<=5 and abs(p[1]-y)<=5:return p
    return drv.pos()

def push(keys,sec=2.5):
    t0=time.time();st=drv.pos()
    while time.time()-t0<sec:
        if dead():return
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('room_name')!='room_water12':return
        diag(keys,0.2)
    log('push',keys,'from',st,'to',drv.pos())

def main():
    drv.attach();t0=time.time();log('w12route start',drv.pos(),'hp',drv.st().get('hp'))
    # Hypothesis: the cyan strip is a downstream current/waterfall entered from
    # upstream/north, not from its side. First climb the left platform north.
    route=[(560,220),(560,100),(620,40),(760,35),(900,35),(1000,40)]
    for x,y in route:
        if drv.st().get('room_name')!='room_water12':break
        log('w12 nav target',x,y,'from',drv.pos())
        safe_nav(x,y,timeout=18)
        log('w12 nav result',drv.pos(),drv.st().get('room_name'))
        time.sleep(.2)
    # At the north/upstream area, probe east and downward entries at several lanes.
    for y in [35,70,110,150,188]:
        if drv.st().get('room_name')!='room_water12':log('ROOM CHANGED',drv.st().get('room_name'),drv.pos());return 0
        safe_nav(620,y,timeout=8)
        safe_nav(700,y,timeout=5)
        for keys in (['right'],['right','down'],['down']):
            push(keys,2.0)
            s=drv.st()
            if s.get('room_name')!='room_water12':log('ROOM CHANGED',s.get('room_name'),drv.pos());return 0
            p=drv.pos()
            if p[0] and p[0]>730:
                log('water crossing progress',p,'keys',keys,'y',y)
    # Fallback: make for the southeast door using greedy targets around the south basin.
    for x,y in [(700,520),(900,520),(1100,540),(1255,540)]:
        if drv.st().get('room_name')!='room_water12':break
        log('w12 fallback target',x,y,'from',drv.pos())
        safe_nav(x,y,timeout=15)
        push(['right'],1.5)
    log('w12route end',drv.st().get('room_name'),drv.pos())
    return 0 if drv.st().get('room_name')!='room_water12' else 3
if __name__=='__main__':sys.exit(main())
