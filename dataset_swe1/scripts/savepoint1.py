# Reach/use room_water_savepoint1, then continue west (main forward path).
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,dead

def ztap(n=1):
    for _ in range(n):drv.tap('z',0.12);time.sleep(.3)

def advance_save(maxt=14):
    t0=time.time();saw=False
    while time.time()-t0<maxt:
        s=drv.st()
        if s.get('choicer'):
            saw=True;log('save choicer',s.get('choice'),repr((s.get('msg') or '')[-130:]))
            ztap(1);continue
        if s.get('dialogue'):
            saw=True;log('save dlg',repr((s.get('msg') or '')[-130:]))
            ztap(1);continue
        if saw:
            log('save finished hp',s.get('hp'),'pos',drv.pos())
            return True
        time.sleep(.15)
    return saw

def retreat_to_saveroom():
    t0=time.time()
    while time.time()-t0<60:
        s=drv.st();room=s.get('room_name')
        if dead():return False
        if room=='room_water_savepoint1':return True
        if room not in ('room_water_bird','room_water11'):
            log('unexpected retreat room',room,drv.pos());return False
        # west doors: x0 in bird, x-5 in water11. Use a scanning west march;
        # plain nav can die against the hub's ledges/currents.
        p=drv.pos()
        if p[0] is not None:
            x0,y0=p;startx=x0
            tw=time.time();stage=0
            while time.time()-tw<3.0 and drv.st().get('room_name')==room:
                diag(['left'],0.22)
                p2=drv.pos()
                if p2[0] is not None and p2[0]<x0-2:break
            # if no west progress, probe down/up while continuing left
            p2=drv.pos()
            if p2[0] is not None and p2[0]>=x0-2:
                for key in ('down','up','down','up'):
                    ts=time.time()
                    while time.time()-ts<1.2 and drv.st().get('room_name')==room:
                        diag(['left',key],0.2)
                        p3=drv.pos()
                        if p3[0] is not None and p3[0]<x0-3:break
                    p3=drv.pos()
                    if p3[0] is not None and p3[0]<x0-3:break
        time.sleep(.15)
    return False

def use_savepoint():
    # obj_savepoint is exactly x210,y100. Try close positions and face it.
    for pos in [(210,118),(210,110),(210,100),(205,115),(215,115),(210,128)]:
        if drv.st().get('room_name')!='room_water_savepoint1':return False
        log('save approach',pos,'from',drv.pos())
        nav(pos[0],pos[1],tol=2,timeout=4,heal=False)
        time.sleep(.15)
        for face in ('up','down','left','right'):
            drv.tap(face,0.06);time.sleep(.08);ztap(1)
            if advance_save(5):
                open('runs/devin_swe1/w9saved.flag','w').write(str(time.time()))
                return True
    return False

def continue_west():
    t0=time.time()
    while time.time()-t0<30:
        s=drv.st()
        if dead():return 1
        if s.get('room_name')!='room_water_savepoint1':
            log('continued to',s.get('room_name'),drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'))
            return 0
        nav(2,120,tol=5,timeout=4,heal=False)
        diag(['left'],0.3)
        time.sleep(.15)
    log('west continue timeout',drv.pos());return 4

def main():
    drv.attach();log('savepoint1 start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    if not retreat_to_saveroom():return 2
    log('in save room',drv.pos(),'objs',drv.st().get('objs'))
    import os
    ok=os.path.exists('runs/devin_swe1/w9saved.flag')
    if not ok:ok=use_savepoint()
    log('save ok',ok,'hp',drv.st().get('hp'))
    return continue_west()
if __name__=='__main__':sys.exit(main())
