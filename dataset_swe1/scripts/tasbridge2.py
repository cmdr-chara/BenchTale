# Frame-aligned Undyne bridge TAS replay.
# Breakthrough: TAS input 41109 begins AFTER the Monster Kid/Undyne cutscene
# at x281, not at room entry. Earlier playback consumed the chase input stream
# during the approach/cutscene, so every later weave/turn was hundreds of
# frames out of phase. Also, menu is disabled in chase rooms: the z/enter/c
# frames around 41184 are not a Punch-Card pause and must not be compressed.
import sys,time,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
import drv,rlib
from rlib import log,dead
from undertale_bench.ipc import _os_key,_focus_game
from taschase import recover_gameover,prewalk,Sender,KEYS,KMAP,COLS

TAS_START=int(os.environ.get('TAS_START','41109'))
TAS_END=int(os.environ.get('TAS_END','42726'))
_actions=np.load('tas_data/tpe_actions.npz')['actions']

def action_keys(fr):
    row=_actions[max(0,min(len(_actions)-1,fr))]
    return tuple(sorted(KMAP[c] for c,v in zip(COLS,row) if v and c in ('L','U','R','D')))

def approach_and_wait_control(send):
    """Walk east to the x281 script, then return exactly when control is restored."""
    log('approach: plain east to undyne script')
    send.send({'right'})
    seen_freeze=False;lastz=0;t0=time.time();lastlog=0
    while time.time()-t0<35:
        s=drv.st();room=s.get('room_name')
        if dead():return False
        if room!='room_water_undynebridge':
            log('approach room change',room,drv.pos());return False
        if room=='room_fastbattle' or rlib.in_spearseg(s):
            log('approach unexpected fastbattle');return False
        p=drv.pos();mv=s.get('mv')
        if p[0] is None:time.sleep(.01);continue
        x,y=p
        # Advance dialogue with real OS-z edges; harmless if no writer is active.
        if (s.get('dialogue') or s.get('choicer') or mv==0) and time.time()-lastz>.65:
            send.release();time.sleep(.02)
            _focus_game();_os_key('z',True);time.sleep(.08);_os_key('z',False)
            lastz=time.time()
        else:
            if not seen_freeze:send.send({'right'})
        if x>260 and mv==0:
            if not seen_freeze:log('undyne script freeze at',p,'frame',s.get('frame'))
            seen_freeze=True
        if seen_freeze and mv==1:
            # One extra poll: avoid treating a flickering transitional mv as release.
            time.sleep(.04)
            s2=drv.st()
            if s2.get('room_name')=='room_water_undynebridge' and s2.get('mv')==1:
                log('CONTROL RESTORED at',drv.pos(),'frame',s2.get('frame'),'hp',s2.get('hp'))
                send.release();time.sleep(.02)
                return True
        if time.time()-lastlog>.8:
            log('approach',p,'mv',mv,'frz',seen_freeze,'hp',s.get('hp'))
            lastlog=time.time()
        time.sleep(.012)
    log('approach timeout',drv.pos())
    return False

def aligned_playback(send):
    s=drv.st();base=s.get('frame');virt=0;lastgf=base
    log('aligned playback start frame',base,'pos',drv.pos(),'tas',TAS_START)
    hits=0;maxidx=TAS_START;lastlog=0;endrel=False
    while True:
        s=drv.st();room=s.get('room_name')
        if dead():
            log('ALIGNED DIED',drv.pos(),'idx',maxidx,'hits',hits);return False
        if room=='room_fastbattle' or rlib.in_spearseg(s):
            hits+=1;send.release()
            log('aligned fastbattle hit',hits,'hp',s.get('hp'),'idx',maxidx,'pos',drv.pos())
            rlib.fastbattle_dodge_gap()
            log('aligned fastbattle exit hp',drv.st().get('hp'),'room',drv.st().get('room_name'))
            # Do not advance virt while outside the overworld.
            lastgf=drv.st().get('frame') or lastgf
            continue
        if s.get('in_battle'):
            send.release();rlib.fleeif();continue
        if room is None:
            time.sleep(.01);continue
        if room!='room_water_undynebridge':
            log('ALIGNED ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'idx',maxidx,'hits',hits)
            send.release();return True
        gf=s.get('frame')
        if gf is None:time.sleep(.005);continue
        if lastgf is not None and gf>=lastgf:
            virt += gf-lastgf
        lastgf=gf
        idx=TAS_START+virt
        maxidx=max(maxidx,idx)
        if idx<=TAS_END:
            send.send(action_keys(idx))
        elif not endrel:
            endrel=True;send.release();log('aligned TAS end',drv.pos(),'hp',s.get('hp'),'frame',gf)
        if time.time()-lastlog>.5:
            log('aligned',idx,'pos',drv.pos(),'hp',s.get('hp'),'keys',send.held,'mv',s.get('mv'),'frame',gf,'hits',hits)
            lastlog=time.time()
        if idx>TAS_END+120:
            # The stream ends in a scripted transition. If it did not fire, keep
            # the same TAS-style oscillation rather than stopping.
            phase=int(time.time()*15)%3
            send.send({'right','up'} | ({'down'} if phase else set()))
        time.sleep(.004)

def main():
    drv.attach();send=Sender()
    try:
        for cycle in range(1,20):
            s=drv.st();room=s.get('room_name')
            log('cycle',cycle,'state',room,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
            if room=='room_gameover':
                send.release();recover_gameover();continue
            if room=='room_water_preundyne':
                if prewalk(send):
                    if approach_and_wait_control(send) and aligned_playback(send):return 0
                continue
            if room=='room_water_undynebridge':
                # Mid-room starts are ambiguous, but if control is free use the
                # post-cutscene stream only when already at/after the trigger.
                p=drv.pos()
                if p[0] is not None and p[0]>=260:
                    if aligned_playback(send):return 0
                elif approach_and_wait_control(send) and aligned_playback(send):return 0
                continue
            log('unhandled state',room,drv.pos());return 0
        return 1
    finally:
        send.release()

if __name__=='__main__':
    sys.exit(main())
