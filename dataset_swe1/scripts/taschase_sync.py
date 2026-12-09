# Frame-synchronous TAS directional-input replay for the Undyne bridge chase.
# Unlike taschase.py, this writes one bridge command per game frame and waits
# for the bridge ack. The TAS's one-frame up/down oscillations (wall-humping)
# are otherwise silently dropped by asynchronous polling.
import sys,time,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
import drv,rlib
from rlib import log,dead
from undertale_bench.ipc import _os_key,_focus_game
import taschase

KEYS=taschase.KEYS
TAS_START=int(os.environ.get('TAS_START','41109'))
TAS_END=int(os.environ.get('TAS_END','42726'))
LOGPATH=os.environ.get('SYNCLOG','runs/devin_swe1/tassync.log')

class FrameSender:
    def __init__(self):
        self.ipc=drv.env.ipc
        self.held=None
        self.ack_frame=None
        self.missed=0
    def send_frame(self,keys,timeout=0.12):
        keys=tuple(sorted(keys))
        try:
            seq=self.ipc.send_keys({k:(k in keys) for k in KEYS})
            fr=self.ipc.wait_ack(seq,timeout=timeout)
            self.held=keys;self.ack_frame=fr
            return fr
        except Exception as e:
            self.missed+=1
            log('frame send miss',self.missed,repr(e),'keys',keys)
            return self.ack_frame
    def release(self):
        try:self.ipc.send_keys({k:False for k in KEYS})
        except Exception:pass
        self.held=None

def recover_gameover():
    log('recovering gameover')
    for i in range(60):
        if drv.st().get('room_name')!='room_gameover':break
        _focus_game();_os_key('z',True);time.sleep(0.11);_os_key('z',False);time.sleep(0.65)
    log('post reload',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))

def prewalk(timeout=80):
    log('prewalk start',drv.pos(),'hp',drv.st().get('hp'))
    ipc=drv.env.ipc;held=None
    def send(keys):
        nonlocal held
        keys=tuple(sorted(keys))
        if keys!=held:
            ipc.send_keys({k:(k in keys) for k in KEYS});held=keys
    t0=time.time();lastprog=time.time();bestx=0;lastz=0
    while time.time()-t0<timeout:
        s=drv.st();room=s.get('room_name')
        if dead():return False
        if room=='room_water_undynebridge':
            log('ENTER UNDYNEBRIDGE',drv.pos(),'frame',s.get('frame'),'hp',s.get('hp'))
            ipc.send_keys({k:False for k in KEYS})
            return True
        if s.get('in_battle'):
            ipc.send_keys({k:False for k in KEYS});held=None;rlib.fleeif();continue
        p=drv.pos()
        if p[0] is None:time.sleep(.025);continue
        x,y=p
        if x>bestx+2:bestx=x;lastprog=time.time()
        keys={'right'}
        if x<245 and y<78:keys={'down'}
        if time.time()-lastprog>5:
            keys={'right','down'} if y<110 else {'right','up'}
            lastprog=time.time()+3
        if (s.get('dialogue') or s.get('choicer')) and time.time()-lastz>.7:
            ipc.send_keys({k:False for k in KEYS});held=None;time.sleep(.03)
            _focus_game();_os_key('z',True);time.sleep(.09);_os_key('z',False)
            lastz=time.time();continue
        send(keys);time.sleep(.02)
    log('prewalk timeout',drv.pos())
    return False

def playback(send,flog):
    s0=drv.st();entry_frame=s0.get('frame')
    log('sync playback arm frame',entry_frame,'pos',drv.pos(),'start',TAS_START)
    idx=TAS_START;hits=0;maxidx=idx;lastpos=None;freeze_frames=0
    # Prime exactly on a frame boundary. The first write is the entry frame's
    # input; wait_ack naturally locks subsequent writes to one-per-frame.
    while True:
        s=drv.st();room=s.get('room_name')
        if dead():
            log('SYNC TAS DIED pos',drv.pos(),'idx',idx,'maxidx',maxidx,'hits',hits)
            return False
        if room=='room_fastbattle' or rlib.in_spearseg(s):
            hits+=1;send.release()
            log('FASTBATTLE hit',hits,'hp',s.get('hp'),'idx',idx,'pos',drv.pos())
            rlib.fastbattle_dodge_gap()
            log('fastbattle exit hp',drv.st().get('hp'),'room',drv.st().get('room_name'))
            continue
        if s.get('in_battle'):
            send.release();rlib.fleeif();continue
        if room is None:
            time.sleep(.005);continue
        if room!='room_water_undynebridge':
            log('SYNC CHASE ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'idx',idx,'maxidx',maxidx,'hits',hits)
            send.release();return True
        mv=s.get('mv')
        if idx<=TAS_END:
            keys=taschase.action_keys(idx)
        else:
            # conservative continuous weave after the recorded stream
            keys={'right','down' if (idx//5)%2==0 else 'up'}
        before=drv.pos()
        fr=send.send_frame(keys)
        s2=drv.st();after=drv.pos()
        # Advance only for frames where overworld movement is free. During the
        # unskippable x281 spear cutscene (which the TAS removes with a Punch
        # Card exploit unavailable in this save), repeat the pre-freeze input
        # index instead of consuming later position-dependent turns.
        if mv==1:
            idx+=1
        else:
            freeze_frames+=1
        maxidx=max(maxidx,idx)
        line='sync %s fr %s pos %s->%s hp %s keys %s mv %s freeze %s hits %s'%(
            idx,fr,before,after,s2.get('hp'),keys,mv,freeze_frames,hits)
        print(line,file=flog,flush=True)
        if fr and fr%15==0:log(line)
        if idx>TAS_END+500:
            log('sync input tail overrun',drv.pos());send.release();return False

def main():
    drv.attach();flog=open(LOGPATH,'w',encoding='utf-8')
    send=FrameSender()
    try:
        for cycle in range(1,12):
            s=drv.st();room=s.get('room_name')
            log('cycle',cycle,'state',room,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
            if room=='room_gameover':send.release();recover_gameover();continue
            if room=='room_water_preundyne':
                if prewalk() and playback(send,flog):return 0
                continue
            if room=='room_water_undynebridge':
                if playback(send,flog):return 0
                continue
            log('unhandled state for taschase_sync',room,drv.pos())
            return 0
        log('taschase_sync cycle limit');return 1
    finally:
        send.release();flog.close()

if __name__=='__main__':sys.exit(main())
