# Return to the water9 save sparkle, interact/save, then head back east.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,dead

def tapz(n=1):
    for _ in range(n):drv.tap('z',0.12);time.sleep(0.32)

def advance_save(maxt=12):
    t0=time.time();saw=False
    while time.time()-t0<maxt:
        s=drv.st()
        if s.get('room_name')!='room_water9':return False
        if s.get('choicer'):
            saw=True;log('save choicer',s.get('choice'),repr((s.get('msg') or '')[-120:]))
            tapz(1);continue
        if s.get('dialogue'):
            saw=True;log('save dialogue',repr((s.get('msg') or '')[-100:]))
            tapz(1);continue
        if saw:
            log('save dialogue finished hp',s.get('hp'))
            return True
        time.sleep(.15)
    return saw

def try_interact_lattice():
    # Estimated sparkle x485-510 (seen at screen center-ish when x516). Search a
    # modest lattice around the north/middle grass lanes. Every z interaction is
    # cheap and this room is safe after the Undyne/Monster Kid scene.
    for y in [100,110,120,90,130,80,140]:
        for x in [490,500,480,510,470,520]:
            if dead():return False
            s=drv.st()
            if s.get('room_name')!='room_water9':return False
            log('save try',x,y,'from',drv.pos())
            nav(x,y,tol=2,timeout=3.2,heal=False)
            time.sleep(.18)
            # interact facing up and down (sparkle may be approached either way)
            for face in ('up','down','right','left'):
                drv.tap(face,0.06);time.sleep(.08)
                tapz(1)
                if advance_save(5):return True
    return False

def main():
    drv.attach();t0=time.time();log('w9save start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    # Retreat west through water_bird and water11 until reaching water9.
    # Backward door chaining spawns near the east edge of each previous room.
    while time.time()-t0<75 and drv.st().get('room_name') in ('room_water_bird','room_water11'):
        if dead():return 1
        nav(4,120,tol=4,timeout=6,heal=False)
        diag(['left'],0.35)
        time.sleep(.2)
    if drv.st().get('room_name')!='room_water9':
        log('not water9 after retreat',drv.st().get('room_name'),drv.pos());return 2
    log('retreated to water9',drv.pos())
    # move west along the grass corridor, scanning around minor obstructions
    ok=try_interact_lattice()
    log('save result',ok,'pos',drv.pos(),'hp',drv.st().get('hp'))
    if ok:
        open('runs/devin_swe1/w9saved.flag','w').write(str(time.time()))
    if not ok:return 3
    # Return east to water_bird. The east door is x840 y120/140.
    t1=time.time()
    while time.time()-t1<90:
        if dead():return 1
        s=drv.st()
        if s.get('room_name')!='room_water9':log('returned room',s.get('room_name'),drv.pos());return 0
        p=drv.pos()
        if p[0] is None:time.sleep(.2);continue
        x,y=p
        if x>820:
            diag(['right'],0.25);continue
        # central lane first; nudge around grass geometry if necessary
        keys=['right']
        if y<110:keys.append('down')
        elif y>135:keys.append('up')
        diag(keys,0.25)
    log('return east timeout',drv.pos());return 4
if __name__=='__main__':sys.exit(main())
