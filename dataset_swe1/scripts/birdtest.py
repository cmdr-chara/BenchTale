# Experimental water_bird crossing controller: systematic edge positions + interact.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,dead

def ztap(n=1):
    for _ in range(n):
        drv.tap('z',0.12);time.sleep(0.35)

def handle_text(maxt=5):
    t0=time.time();saw=False
    while time.time()-t0<maxt:
        s=drv.st()
        if s.get('choicer'):
            log('bird choicer',repr((s.get('msg') or '')[-160:]),'choice',s.get('choice'))
            # choose first option (usually affirmative)
            drv.tap('z',0.12);time.sleep(0.5);saw=True;continue
        if s.get('dialogue'):
            saw=True;ztap(1);continue
        if saw:return True
        time.sleep(0.15)
    return saw

def main():
    drv.attach();t0=time.time()
    log('birdtest start',drv.pos(),drv.st().get('plot'))
    # Try a systematic lattice near the left edge. For each y: approach, release,
    # face right, interact, then keep walking right briefly for automatic triggers.
    ys=[140,130,120,110,100,90,80]
    xs=[118,122,126]
    while time.time()-t0<180:
        s=drv.st();room=s.get('room_name')
        if dead():log('DIED');return 1
        if room!='room_water_bird':log('ROOM CHANGED',room,drv.pos(),'plot',s.get('plot'));return 0
        if handle_text(1.2):continue
        for y in ys:
            for x in xs:
                s=drv.st()
                if s.get('room_name')!='room_water_bird':log('ROOM CHANGED',s.get('room_name'),drv.pos());return 0
                if dead():return 1
                log('bird try target',x,y,'from',drv.pos())
                nav(x,y,tol=2,timeout=3.5,heal=False)
                time.sleep(0.25)
                # face right without continuing to hold it, then interact several ways
                drv.tap('right',0.08);time.sleep(0.15)
                ztap(2)
                if handle_text(4):
                    log('bird text seen at',drv.pos())
                # automatic trigger attempt: walk into the gap for 1.4s at this y
                tw=time.time();x0=(drv.pos()[0] or 0)
                while time.time()-tw<1.4:
                    ss=drv.st()
                    if ss.get('room_name')!='room_water_bird':log('ROOM CHANGED',ss.get('room_name'),drv.pos());return 0
                    if ss.get('dialogue') or ss.get('choicer'):break
                    diag(['right'],0.18)
                p=drv.pos();log('bird push result',p,'fromx',x0,'dlg',drv.st().get('dialogue'),'ch',drv.st().get('choicer'))
                if p[0] and p[0]>132:
                    log('bird progress past edge',p)
                    # continue east to door
                    nav(310,120,tol=4,timeout=8,heal=False)
                if handle_text(2):continue
        log('bird lattice cycle complete - retrying')
    log('birdtest timeout',drv.pos());return 3
if __name__=='__main__':sys.exit(main())
