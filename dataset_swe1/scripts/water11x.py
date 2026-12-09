# Explore water11 hub exits instead of the bird dead-end.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,dead

def retreat_if_bird():
    t0=time.time()
    while time.time()-t0<25 and drv.st().get('room_name')=='room_water_bird':
        if dead():return False
        nav(4,120,tol=4,timeout=4,heal=False)
        diag(['left'],0.3)
        time.sleep(.15)
    return drv.st().get('room_name')!='room_water_bird'

def push_dir(keys,sec=2.0):
    t0=time.time()
    while time.time()-t0<sec:
        if drv.st().get('room_name')!='room_water11':return True
        diag(keys,0.22)
    return False

def main():
    drv.attach();t0=time.time()
    log('water11x start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    if drv.st().get('room_name')=='room_water_bird':
        retreat_if_bird()
    if drv.st().get('room_name')!='room_water11':
        log('not water11',drv.st().get('room_name'),drv.pos());return 2
    try:drv.shot('runs/devin_swe1/w11_hub.png')
    except Exception:pass
    # Exits visible in obj telemetry: north doorA x300,y75; upper-south doorC
    # x440,y330; lower-south doorC x380,y520. East is the bird dead-end.
    # Try north first as the likely main continuation, then south branches.
    tries=[((440,330),['down'],'south-upper'),((380,520),['down'],'south-lower')]
    for (tx,ty),keys,label in tries:
        if drv.st().get('room_name')!='room_water11':break
        log('hub try',label,tx,ty,'from',drv.pos())
        nav(tx,ty,tol=3,timeout=18,heal=False)
        log('hub nav end',label,drv.pos())
        push_dir(keys,2.5)
        s=drv.st()
        if s.get('room_name')!='room_water11':
            log('HUB EXIT',label,s.get('room_name'),drv.pos(),'plot',s.get('plot'))
            return 0
        time.sleep(.3)
    # If direct navigation failed, systematic small scan around north doorway.
    log('hub primary tries failed - scanning north/south lanes')
    for y in [75,100,140,180,240,330,420,520]:
        for x in [300,340,380,420]:
            if drv.st().get('room_name')!='room_water11':log('ROOM CHANGED',drv.st().get('room_name'),drv.pos());return 0
            nav(x,y,tol=3,timeout=5,heal=False)
            diag(['up' if y<200 else 'down'],0.4)
    log('water11x exhausted',drv.st().get('room_name'),drv.pos())
    return 3
if __name__=='__main__':sys.exit(main())
