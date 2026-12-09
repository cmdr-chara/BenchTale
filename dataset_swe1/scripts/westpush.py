# Westbound corridor/hub navigator: bird dead-end -> water11 -> savepoint -> west continuation.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,diag,dead

def main():
    drv.attach();t0=time.time();cur=None;bestx=99999;progtime=time.time();stage=0
    allowed=('room_water_bird','room_water11','room_water_savepoint1')
    log('westpush start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    while time.time()-t0<300:
        s=drv.st();room=s.get('room_name')
        if dead():log('DIED');return 1
        if s.get('in_battle') or room=='room_battle':
            rlib.fleeif();continue
        if room is None:time.sleep(.2);continue
        if room not in allowed:
            log('WESTPUSH ROOM CHANGED',room,drv.pos(),'plot',s.get('plot'))
            return 0
        if room!=cur:
            cur=room;bestx=99999;progtime=time.time();stage=0
            log('west room',room,drv.pos(),'objs',s.get('objs'))
            time.sleep(.25);continue
        if s.get('dialogue') or s.get('choicer'):
            drv.tap('z',0.2);time.sleep(.2);continue
        p=drv.pos()
        if p[0] is None:time.sleep(.2);continue
        x,y=p
        if x<bestx-2:
            bestx=x;progtime=time.time();stage=0
        if time.time()-progtime<0.7:
            keys=['left']
            # stay near the door lane when possible, but do not overcorrect in open corridors
            if room!='room_water11':
                if y<105:keys.append('down')
                elif y>145:keys.append('up')
            diag(keys,0.2)
            continue
        stage+=1
        log('west stuck',room,x,y,'stage',stage)
        if stage>12:
            log('west exhausted',room,drv.pos());return 3
        # probe vertically with increasing amplitude while holding left.
        key='down' if stage%2==1 else 'up'
        depth=35+stage*25;starty=y;ts=time.time()
        while time.time()-ts<1.8 and abs((drv.pos()[1] or y)-starty)<depth:
            if dead():return 1
            ss=drv.st()
            if ss.get('in_battle') or ss.get('room_name')=='room_battle':rlib.fleeif();continue
            if ss.get('room_name')!=room:break
            diag(['left',key],0.18)
            p2=drv.pos()
            if p2[0] is not None and p2[0]<x-3:
                log('west unblocked',p2);break
        progtime=time.time()
    log('westpush timeout',drv.pos());return 4
if __name__=='__main__':sys.exit(main())
