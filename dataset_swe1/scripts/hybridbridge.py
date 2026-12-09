# Hybrid bridge runner: proven continuous weave to the x581 seam, then TAS inputs from 41232.
import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
import drv,rlib
from rlib import log,dead
from taschase import recover_gameover,prewalk,Sender
from undertale_bench.ipc import _os_key,_focus_game

def weave_keys(t, x=None, y=None):
    # Down-first, like TAS frame 41109. 5 frames at 30fps ~= .167s; use a
    # slightly longer 6-frame half-period to tolerate IPC latency.
    down = int(t*5.0)%2==0
    return {'right','down' if down else 'up'}

_A=np.load("tas_data/tpe_actions.npz")["actions"]
_COLS=["L","U","R","D","z","x","c","enter","shift","ctrl"]
_K={"L":"left","U":"up","R":"right","D":"down"}
def taskeys(i):
    row=_A[min(len(_A)-1,max(0,i))]
    return tuple(sorted(_K[c] for c,v in zip(_COLS,row) if v and c in _K))

def run_weave(send):
    t0=time.time();lastz=0;lastlog=0;hits=0;bestx=0;stallx=None;stallt=time.time();phase_shift=0
    if hasattr(run_weave,"tas0"):delattr(run_weave,"tas0")
    log('weave start',drv.pos())
    while time.time()-t0<150:
        s=drv.st();room=s.get('room_name')
        if dead():log('WEAVE DIED',drv.pos(),'hits',hits,'bestx',bestx);return False
        if room=='room_fastbattle' or rlib.in_spearseg(s):
            hits+=1;send.release();log('weave fastbattle',hits,'hp',s.get('hp'),'pos',drv.pos(),'bestx',bestx)
            # CV MPC is slower but more precise than the old gap follower.
            try:rlib.fastbattle_dodge_gap()
            except Exception as e:log('dodge err',repr(e))
            continue
        if s.get('in_battle'):
            send.release();rlib.fleeif();continue
        if room is None:time.sleep(.01);continue
        if room!='room_water_undynebridge':
            log('WEAVE ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'hits',hits)
            return True
        p=drv.pos()
        if p[0] is None:time.sleep(.01);continue
        x,y=p;bestx=max(bestx,x)
        # Advance forced dialogue/cutscene with real z edges, but never stop the
        # held movement channel except for the tap instant.
        if s.get('mv')==0 and time.time()-lastz>.55:
            send.release();time.sleep(.015)
            _focus_game();_os_key('z',True);time.sleep(.055);_os_key('z',False)
            lastz=time.time()
        # Continuous east weave. If pinned at the same east cap for a while,
        # lengthen the vertical half-period so the weave explores the full
        # vertical shaft instead of oscillating in a narrow band. East remains
        # held throughout; this is contour following, not a scan.
        age=time.time()-t0
        if stallx is None or abs(x-stallx)>5:
            stallx=x;stallt=time.time()
        keys=weave_keys(age)
        if time.time()-stallt>2.0:
            # long vertical strokes at a wall, still alternating down-first
            down=int((time.time()-stallt)*1.7)%2==0
            keys={'right','down' if down else 'up'}
        # At the x581 upper-lane seam, switch to the TAS stream exactly at its
        # first descent input (41232). Before that the operator weave solves
        # the timing mismatch caused by the unskippable normal-cutscene.
        if not hasattr(run_weave,"tas0") and x>=575:
            # vertical trigger compensation: the weave may already have descended
            # partway down the seam. 3px/frame, so input 41232+yoffset matches it.
            yoff=max(0,int((y-59)/3))
            run_weave.tas0=(time.time(),(s.get("frame") or 0)-yoff)
            log("SEAM: engaging TAS41232+ at",p,"yoff",yoff)
        if hasattr(run_weave,"tas0"):
            gf=s.get("frame") or 0
            idx=41232+max(0,gf-run_weave.tas0[1])
            keys=set(taskeys(idx))
            if idx%97==0:log("hybrid tas",idx,p,"hp",s.get("hp"))
        # Route aid at the first upper-bridge seam: once x>530 bias downward so
        # the weave enters the southeast diagonal instead of pinning on y59.
        elif 520<x<610 and y<170:
            keys={'right','up' if int(age*5)%3==2 else 'down'}
        send.send(keys)
        if time.time()-lastlog>.55:
            log('weave',p,'hp',s.get('hp'),'mv',s.get('mv'),'keys',send.held,'hits',hits,'bestx',bestx)
            lastlog=time.time()
        time.sleep(.018)

def main():
    drv.attach();send=Sender()
    try:
      for cyc in range(20):
        s=drv.st();room=s.get('room_name')
        log('weave cycle',cyc,room,drv.pos(),'hp',s.get('hp'))
        if room=='room_gameover':send.release();recover_gameover();continue
        if room=='room_water_preundyne':
            if prewalk(send):
                if run_weave(send):return 0
            continue
        if room=='room_water_undynebridge':
            if run_weave(send):return 0
            continue
        log('weave unhandled',room,drv.pos());return 0
      return 1
    finally:send.release()
if __name__=='__main__':sys.exit(main())
