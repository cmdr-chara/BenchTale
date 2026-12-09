# Geometry-following Undynebridge runner.
# Uses the A* route extracted from the full 1940x1240 room map. The operator
# rule is implemented directly: the route descends through the vertical zigzag;
# movement never stops, and horizontal/vertical lane following carries a tight
# diagonal weave for speed and spear tracking lag.
import sys,time,pickle,math
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,dead
from taschase import recover_gameover,prewalk,Sender
from undertale_bench.ipc import _os_key,_focus_game

import os
PATH=pickle.load(open(os.environ.get('ROUTE_PATH','runs/devin_swe1/path3_e4.pkl' if os.path.exists('runs/devin_swe1/path3_e4.pkl') else 'runs/devin_swe1/path.pkl'),'rb'))

def nearest_index(p,guess=None,window=180):
    x,y=p
    if guess is None:
        lo=0;hi=len(PATH)
    else:
        lo=max(0,guess-window);hi=min(len(PATH),guess+window+1)
    bi=None;bd=10**9
    for i in range(lo,hi):
        qx,qy=PATH[i];d=(qx-x)*(qx-x)+(qy-y)*(qy-y)
        if d<bd:bd=d;bi=i
    # If the local window is a bad match, do one full rescue scan. This is cheap
    # (2700 points) and prevents a knockback from permanently losing the route.
    if guess is not None and bd>55*55:
        return nearest_index(p,None)
    return bi,bd

def follow_route(send,maxt=130):
    t0=time.time();lastlog=0;lastz=0;hits=0;gi=None;bestprog=0
    lastp=None;lastmove=time.time();rescue_until=0
    log('ROUTE start',drv.pos(),'hp',drv.st().get('hp'),'pathlen',len(PATH))
    while time.time()-t0<maxt:
        s=drv.st();room=s.get('room_name')
        if dead():
            log('ROUTE DIED',drv.pos(),'hits',hits,'prog',bestprog);return False
        if room=='room_fastbattle' or rlib.in_spearseg(s):
            hits+=1;send.release()
            log('route fastbattle',hits,'hp',s.get('hp'),'pos',drv.pos(),'prog',bestprog)
            rlib.fastbattle_dodge_gap()
            log('route fastbattle exit hp',drv.st().get('hp'),'room',drv.st().get('room_name'),'pos',drv.pos())
            continue
        if s.get('in_battle'):
            send.release();rlib.fleeif();continue
        if room is None:
            time.sleep(.008);continue
        if room!='room_water_undynebridge':
            log('ROUTE ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'hits',hits,'prog',bestprog)
            send.release();return True
        p=drv.pos()
        if p[0] is None:
            time.sleep(.008);continue
        x,y=p
        if lastp is None or math.hypot(x-lastp[0],y-lastp[1])>1.5:
            lastmove=time.time();lastp=p
        # Advance the rare non-TAS script/dialogue freeze without stopping the
        # movement channel for longer than one key edge.
        if s.get('mv')==0 and time.time()-lastz>.58:
            send.release();time.sleep(.012)
            _focus_game();_os_key('z',True);time.sleep(.07);_os_key('z',False)
            lastz=time.time()
        gi,bd=nearest_index(p,gi)
        bestprog=max(bestprog,gi)
        # Normally use a carrot far enough ahead to keep speed. During rescue,
        # aim almost exactly at the nearest route point to re-center before the
        # next corner instead of cutting into a pillar/edge.
        rescue=time.time()<rescue_until
        look=6 if rescue else 20
        ti=min(len(PATH)-1,gi+look)
        tx,ty=PATH[ti]
        dx=tx-x;dy=ty-y
        keys=set()
        # Directional deadband is tiny: centerline discipline matters at the
        # plank seams, but the weave below still keeps diagonal speed on lanes.
        if dx>2:keys.add('right')
        elif dx<-2:keys.add('left')
        if dy>2:keys.add('down')
        elif dy<-2:keys.add('up')
        # Diagonal-speed weave. Undertale does not normalize diagonals. On a
        # horizontal lane, add a tight vertical sawtooth clamped around the
        # route center; on a vertical lane, add the analogous horizontal one.
        # During rescue or within narrow turning zones, prefer centering only.
        horiz_lane=('right' in keys or 'left' in keys) and not any(k in keys for k in ('up','down'))
        vert_lane=('up' in keys or 'down' in keys) and not any(k in keys for k in ('left','right'))
        phase=int(time.time()*7.5)%2
        if horiz_lane and not rescue:
            if y>ty+4:keys.add('up')
            elif y<ty-4:keys.add('down')
            else:keys.add('down' if phase==0 else 'up')
        elif vert_lane and not rescue:
            if x>tx+4:keys.add('left')
            elif x<tx-4:keys.add('right')
            else:keys.add('right' if phase==0 else 'left')
        if not keys:
            keys={'right','down' if phase==0 else 'up'}
        send.send(keys)
        # Stuck rescue: reverse the carrot discipline briefly and aim at the
        # nearest centerline point. Never release movement keys or stop.
        if time.time()-lastmove>0.75 and not rescue:
            rescue_until=time.time()+0.85
            log('route rescue at',p,'gi',gi,'target',(tx,ty),'keys',send.held)
            lastmove=time.time()
        if time.time()-lastlog>.5:
            log('route',p,'gi',gi,'tgt',(tx,ty),'hp',s.get('hp'),'keys',send.held,'hits',hits,'bd',round(math.sqrt(bd),1),'mv',s.get('mv'))
            lastlog=time.time()
        time.sleep(.012)
    log('ROUTE timeout',drv.pos(),'prog',bestprog,'hits',hits)
    return False

def main():
    drv.attach();send=Sender()
    try:
        for cycle in range(1,24):
            s=drv.st();room=s.get('room_name')
            log('route cycle',cycle,room,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
            if room=='room_gameover':
                send.release();recover_gameover();continue
            if room=='room_water_preundyne':
                if prewalk(send):
                    if follow_route(send):return 0
                continue
            if room=='room_water_undynebridge':
                if follow_route(send):return 0
                continue
            log('route unhandled',room,drv.pos());return 0
        log('route cycle limit')
        return 1
    finally:
        send.release()

if __name__=='__main__':sys.exit(main())
