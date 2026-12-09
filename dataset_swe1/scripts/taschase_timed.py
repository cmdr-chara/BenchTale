# Precisely timed directional TAS replay for the Undyne bridge chase.
# A dedicated real-time thread emits key states at 30 Hz aligned to observed
# game-frame boundaries. This preserves the TAS's one-frame wall-hump inputs
# without the skipped frames caused by state polling, logging, or ack waits.
import sys,time,os,threading
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,dead
from undertale_bench.ipc import _os_key,_focus_game
import taschase

KEYS=taschase.KEYS
TAS_START=int(os.environ.get('TAS_START','41109'))
TAS_END=int(os.environ.get('TAS_END','42726'))
FPS=30.0

class TimedSender:
    def __init__(self):
        self.ipc=drv.env.ipc
        self.held=None
        self.idx=TAS_START
        self.paused=False
        self.active=False
        self.stop=False
        self.thread=None
        self.sent=0
        self.changed=0
    def _send(self,keys):
        keys=tuple(sorted(keys))
        if keys==self.held:return
        self.ipc.send_keys({k:(k in keys) for k in KEYS})
        self.held=keys;self.changed+=1
    def release(self):
        try:self.ipc.send_keys({k:False for k in KEYS})
        except Exception:pass
        self.held=None
    def start(self):
        self.stop=False;self.active=True
        self.thread=threading.Thread(target=self._run,daemon=True)
        self.thread.start()
    def _run(self):
        # Align emission just after an observed frame boundary, then hold a
        # exact 30 Hz cadence with a short busy wait at the end.
        lastfr=(drv.st().get('frame') or 0)
        while not self.stop:
            fr=drv.st().get('frame') or lastfr
            if fr!=lastfr:break
            time.sleep(.001)
        tnext=time.perf_counter()+0.002
        while not self.stop:
            if self.active:
                if self.idx<=TAS_END:
                    keys=taschase.action_keys(self.idx)
                else:
                    keys={'right','down' if (self.idx//5)%2==0 else 'up'}
                try:self._send(keys)
                except Exception as e:log('timed send err',repr(e))
                self.sent+=1
                if not self.paused:self.idx+=1
            tnext+=1.0/FPS
            while True:
                now=time.perf_counter();rem=tnext-now
                if rem<=0:break
                if rem>0.006:time.sleep(rem-0.004)
                else:time.sleep(0.0002)
            # If we somehow fall badly behind (fastbattle/menu intrusion),
            # reset the cadence rather than bursting input transitions.
            if time.perf_counter()-tnext>0.10:tnext=time.perf_counter()

def recover_gameover():
    log('recovering gameover')
    for i in range(60):
        if drv.st().get('room_name')!='room_gameover':break
        _focus_game();_os_key('z',True);time.sleep(.11);_os_key('z',False);time.sleep(.65)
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

def playback(send):
    s0=drv.st();log('timed playback arm frame',s0.get('frame'),'pos',drv.pos(),'start',TAS_START)
    send.idx=TAS_START;send.paused=False;send.active=True
    if not send.thread or not send.thread.is_alive():send.start()
    hits=0;maxidx=send.idx;lastlog=0;lastidx=-1;frozen=0
    while True:
        s=drv.st();room=s.get('room_name')
        if dead():
            log('TIMED TAS DIED pos',drv.pos(),'idx',send.idx,'maxidx',maxidx,'hits',hits)
            send.active=False;return False
        if room=='room_fastbattle' or rlib.in_spearseg(s):
            hits+=1
            send.active=False;send.release()
            log('FASTBATTLE hit',hits,'hp',s.get('hp'),'idx',send.idx,'pos',drv.pos())
            rlib.fastbattle_dodge_gap()
            log('fastbattle exit hp',drv.st().get('hp'),'room',drv.st().get('room_name'))
            send.active=True
            continue
        if s.get('in_battle'):
            send.active=False;send.release();rlib.fleeif();send.active=True;continue
        if room is None:time.sleep(.01);continue
        if room!='room_water_undynebridge':
            log('TIMED CHASE ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'idx',send.idx,'maxidx',maxidx,'hits',hits)
            send.active=False;send.release();return True
        # Hold the input index during the uns skipped spear cutscene and during
        # spear-contact freezes, but keep the 30Hz emission alive so the exact
        # key state is already correct on the first free frame.
        send.paused=(s.get('mv')!=1)
        if send.paused:frozen+=1
        maxidx=max(maxidx,send.idx)
        now=time.time()
        if now-lastlog>.5:
            log('timed',send.idx,'pos',drv.pos(),'hp',s.get('hp'),'keys',send.held,'mv',s.get('mv'),'frozen',frozen,'sent',send.sent,'changed',send.changed,'hits',hits)
            lastlog=now
        if send.idx>TAS_END+500:
            log('timed input tail overrun',drv.pos());send.active=False;send.release();return False
        time.sleep(.012)

def main():
    drv.attach();send=TimedSender()
    try:
        for cycle in range(1,15):
            s=drv.st();room=s.get('room_name')
            log('cycle',cycle,'state',room,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
            if room=='room_gameover':send.active=False;send.release();recover_gameover();continue
            if room=='room_water_preundyne':
                if prewalk() and playback(send):return 0
                continue
            if room=='room_water_undynebridge':
                if playback(send):return 0
                continue
            log('unhandled state for taschase_timed',room,drv.pos())
            return 0
        log('taschase_timed cycle limit');return 1
    finally:
        send.stop=True;send.active=False;send.release()

if __name__=='__main__':sys.exit(main())
