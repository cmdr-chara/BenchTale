# Correctly aligned Undynebridge TAS replay.
# Prior runners used input 41109, which the video proves is still the bridge-seed
# puzzle. The undynebridge fade-in completes around input frame 41580; the
# successful crossing is 41580..~42880. Replay that stream from live room entry.
import sys,time,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
import drv,rlib
from rlib import log,dead
from taschase import recover_gameover,prewalk,Sender,KEYS,KMAP,COLS
from undertale_bench.ipc import _os_key,_focus_game

TAS_START=int(os.environ.get('TAS_START','41580'))
# The video exits the bridge around 42880-42900. Keep a little tail in case
# local timing is late, but success is detected by room change rather than EOF.
TAS_END=int(os.environ.get('TAS_END','42920'))
_actions=np.load('tas_data/tpe_actions.npz')['actions']

def action_keys(fr):
    row=_actions[max(0,min(len(_actions)-1,fr))]
    return tuple(sorted(KMAP[c] for c,v in zip(COLS,row) if v and c in ('L','U','R','D')))

def fallback_keys(p,t):
    # Operator-rule fallback: east plus a downward-biased diagonal weave. Never
    # stop; vertical progress is progress. If somehow deep already, balance the
    # weave so we do not pin against the bottom.
    x,y=p
    downbeat=int(t*7.0)%3
    vertical='up' if downbeat==2 and y>180 else 'down'
    return {'right',vertical}

def play(send):
    s0=drv.st();base=s0.get('frame')
    log('ENTRY TAS playback start frame',base,'pos',drv.pos(),'tas',TAS_START,'hp',s0.get('hp'))
    virt=0;lastgf=base;maxidx=TAS_START;hits=0;lastlog=0;lastz=0;t0=time.time();lastpos=(None,None)
    end_notice=False
    while time.time()-t0<95:
        s=drv.st();room=s.get('room_name')
        if dead():
            log('ENTRY TAS DIED',drv.pos(),'idx',maxidx,'hits',hits);return False
        if room=='room_fastbattle' or rlib.in_spearseg(s):
            hits+=1;send.release()
            log('entry fastbattle hit',hits,'hp',s.get('hp'),'idx',maxidx,'pos',drv.pos())
            rlib.fastbattle_dodge_gap()
            log('entry fastbattle exit hp',drv.st().get('hp'),'room',drv.st().get('room_name'))
            lastgf=drv.st().get('frame') or lastgf
            continue
        if s.get('in_battle'):
            send.release();rlib.fleeif();continue
        if room is None:
            time.sleep(.008);continue
        if room!='room_water_undynebridge':
            log('ENTRY TAS ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'idx',maxidx,'hits',hits)
            send.release();return True
        gf=s.get('frame');p=drv.pos()
        if gf is None or p[0] is None:
            time.sleep(.006);continue
        if lastgf is not None and gf>=lastgf:
            delta=gf-lastgf
        else:
            delta=0
        lastgf=gf
        # Consume TAS time only while overworld movement is free. If the normal
        # (non-TAS) cutscene freezes us, advance it with real z edges instead.
        if s.get('mv')==1:
            virt += delta
        elif time.time()-lastz>.58:
            send.release();time.sleep(.015)
            _focus_game();_os_key('z',True);time.sleep(.075);_os_key('z',False)
            lastz=time.time()
        idx=TAS_START+virt
        maxidx=max(maxidx,idx)
        if idx<=TAS_END:
            keys=set(action_keys(idx))
        else:
            if not end_notice:
                log('entry TAS input tail reached',p,'hp',s.get('hp'),'frame',gf);end_notice=True
            keys=fallback_keys(p,time.time())
        # Directional input is continuous. If the TAS intentionally has no keys
        # for a frame, preserve eastward motion rather than becoming a spear magnet.
        if not keys:
            keys={'right','down' if int(time.time()*7)%2==0 else 'up'}
        send.send(keys)
        if time.time()-lastlog>.5:
            log('entrytas',idx,'pos',p,'hp',s.get('hp'),'keys',send.held,'mv',s.get('mv'),'frame',gf,'hits',hits)
            lastlog=time.time()
        lastpos=p
        time.sleep(.004)
    log('ENTRY TAS timeout',drv.pos(),'idx',maxidx,'hits',hits)
    return False

def main():
    drv.attach();send=Sender()
    try:
        for cycle in range(1,24):
            s=drv.st();room=s.get('room_name')
            log('entry cycle',cycle,room,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
            if room=='room_gameover':
                send.release();recover_gameover();continue
            if room=='room_water_preundyne':
                if prewalk(send):
                    # Entry detection is the first live undynebridge state. This is
                    # the local analogue of TAS frame 41580 (fade-in complete).
                    if play(send):return 0
                continue
            if room=='room_water_undynebridge':
                # Mid-room recovery is ambiguous. If very near entry, replay from
                # the start; otherwise still use the stream — its early descent is
                # the correct default almost everywhere in the first half.
                if play(send):return 0
                continue
            log('entry unhandled',room,drv.pos());return 0
        log('entry cycle limit')
        return 1
    finally:
        send.release()

if __name__=='__main__':sys.exit(main())
