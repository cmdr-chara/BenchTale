# Probe water12 waterfall entry points along the east edge.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,dead

def holdkeys(keys,sec):
    t0=time.time();start=drv.pos()
    while time.time()-t0<sec:
        if dead():return start,drv.pos()
        if drv.ib():drv.flee();continue
        if drv.st().get('room_name')!='room_water12':return start,drv.pos()
        diag(keys,0.18)
    return start,drv.pos()

def main():
    drv.attach();t0=time.time();log('w12test start',drv.pos(),'hp',drv.st().get('hp'))
    # Try water-entry positions along the visible edge. Holding right alone is
    # tested separately from down+right because diagonal scanning may deflect.
    ys=[263,300,340,360,400,440,470]
    while time.time()-t0<180:
        if dead():log('DIED');return 1
        if drv.st().get('room_name')!='room_water12':log('ROOM CHANGED',drv.st().get('room_name'),drv.pos());return 0
        for y in ys:
            log('w12 try y',y,'from',drv.pos())
            nav(696,y,tol=3,timeout=5,heal=False)
            for keys,label in [(['right'],'R'),(['right','down'],'RD'),(['right','up'],'RU'),(['down'],'D')]:
                st,en=holdkeys(keys,1.4)
                s=drv.st()
                log('w12 push',label,'y',y,'start',st,'end',en,'room',s.get('room_name'))
                if s.get('room_name')!='room_water12':return 0
                if en[0] and en[0]>710:
                    log('W12 EAST PROGRESS',en,'via',label,y)
                    # commit east/down whatever happens
                    holdkeys(['right'],2)
                    return 0
                if en[1] and en[1]>y+35:
                    log('W12 DOWNSTREAM PROGRESS',en,'via',label,y)
            # occasional interaction probe at edge
            drv.tap('z',0.1);time.sleep(.25)
            if drv.st().get('dialogue') or drv.st().get('choicer'):
                log('w12 text/ch',drv.pos(),repr((drv.st().get('msg') or '')[-150:]))
                drv.tap('z',0.2)
    log('w12test timeout',drv.pos());return 3
if __name__=='__main__':sys.exit(main())
