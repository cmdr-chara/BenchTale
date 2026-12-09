# TAS-replay Undyne bridge chase controller.
# Uses the LucasWills True-Pacifist input segment decoded in tas_data. The
# chase is geometry- and frame-sensitive, so this replays the actual input
# stream synchronized to the live game frame counter instead of scanning.
import sys,time,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
import drv,rlib
from rlib import log,dead
from undertale_bench.ipc import _os_key,_focus_game

KEYS=('left','right','up','down','z','x','c','enter','shift','ctrl','f4')
TAS_START=int(os.environ.get('TAS_START','41109'))
TAS_END=int(os.environ.get('TAS_END','42726'))
COLS=['L','U','R','D','z','x','c','enter','shift','ctrl']
KMAP={'L':'left','U':'up','R':'right','D':'down','z':'z','x':'x','c':'c','enter':'enter','shift':'shift','ctrl':'ctrl'}
_actions=np.load('tas_data/tpe_actions.npz')['actions']

def action_keys(fr):
    row=_actions[max(0,min(len(_actions)-1,fr))]
    
    # The source TAS menu-buffers and reads a Punch Card here as a cutscene
    # glitch. This save has no Punch Card, and on this runtime those confirm
    # inputs only interact with echo flowers/signs or open the menu. Keep the
    # frame-perfect movement stream, but strip every non-direction key.
    return tuple(sorted(KMAP[c] for c,v in zip(COLS,row) if v and c in ('L','U','R','D')))

class Sender:
    def __init__(self):
        self.held=None
    def send(self,keys):
        keys=tuple(sorted(keys))
        if keys==self.held:return
        try:
            drv.env.ipc.send_keys({k:(k in keys) for k in KEYS})
            self.held=keys
        except Exception as e:
            log('send err',repr(e))
    def release(self):
        if self.held:
            try:drv.env.ipc.send_keys({k:False for k in KEYS})
            except Exception:pass
            self.held=None

def recover_gameover():
    log('recovering gameover')
    for i in range(50):
        if drv.st().get('room_name')!='room_gameover':break
        _focus_game()
        _os_key('z',True);time.sleep(0.11);_os_key('z',False);time.sleep(0.65)
    log('post reload',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))

def prewalk(send,timeout=80):
    """Continuous-key preundyne crossing; returns True on undynebridge entry."""
    log('prewalk start',drv.pos(),'hp',drv.st().get('hp'))
    t0=time.time();lastprog=time.time();bestx=0;lastz=0
    while time.time()-t0<timeout:
        s=drv.st();room=s.get('room_name')
        if dead():return False
        if room=='room_water_undynebridge':
            log('ENTER UNDYNEBRIDGE',drv.pos(),'frame',s.get('frame'),'hp',s.get('hp'))
            return True
        if room not in ('room_water_preundyne',None):
            log('prewalk unexpected room',room,drv.pos());time.sleep(0.05);continue
        if s.get('in_battle'):
            send.release();rlib.fleeif();continue
        p=drv.pos()
        if p[0] is None:
            time.sleep(0.025);continue
        x,y=p
        if x>bestx+2:
            bestx=x;lastprog=time.time()
        # Exact measured save-crystal bypass from pu.py: first step south,
        # then east. Keep keys held continuously; no scanning or stopping.
        keys={'right'}
        if x<245 and y<78:keys={'down'}
        if time.time()-lastprog>5:
            keys={'right','down'} if y<110 else {'right','up'}
            lastprog=time.time()+3
        if (s.get('dialogue') or s.get('choicer')) and time.time()-lastz>0.7:
            send.release();time.sleep(0.03)
            _focus_game();_os_key('z',True);time.sleep(0.09);_os_key('z',False)
            lastz=time.time();continue
        send.send(keys)
        time.sleep(0.02)
    log('prewalk timeout',drv.pos())
    return False

def playback(send):
    s0=drv.st()
    first_frame=s0.get('frame')
    first_t=time.time()
    log('tas playback arm frame',first_frame,'pos',drv.pos(),'start',TAS_START)
    lastgf=None;move_frames=0;lastkeys=None;lastlog=0;lastshot=0;hits=0;end_release=False
    maxidx=TAS_START
    while True:
        s=drv.st();room=s.get('room_name')
        if dead():
            log('TAS DIED pos',drv.pos(),'maxidx',maxidx,'hits',hits)
            return False
        if room=='room_fastbattle' or rlib.in_spearseg(s):
            hits+=1
            send.release()
            log('FASTBATTLE hit',hits,'hp',s.get('hp'),'idx',maxidx,'pos',drv.pos())
            rlib.fastbattle_dodge_gap()
            log('fastbattle exit hp',drv.st().get('hp'),'room',drv.st().get('room_name'))
            lastgf=drv.st().get('frame')
            continue
        if s.get('in_battle'):
            send.release();rlib.fleeif();continue
        if room is None:
            time.sleep(0.015);continue
        if room!='room_water_undynebridge':
            log('CHASE ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'idx',maxidx,'hits',hits)
            send.release()
            return True
        gf=s.get('frame')
        p=drv.pos()
        if gf is None:
            time.sleep(0.01);continue
        # Advance the TAS clock only while overworld movement is actually
        # free. The x281 Undyne cutscene and any spear-hit fastbattle freeze
        # the player but must not consume movement inputs; otherwise every
        # later turn is taken hundreds of pixels out of phase.
        if lastgf is None:
            delta=0
        else:
            delta=max(0,int(gf-lastgf))
        lastgf=gf
        if s.get('mv')==1 and p[0] is not None:
            move_frames+=delta
        idx=TAS_START+move_frames
        # TAS frames 41181-41192 are a Punch Card menu/card pause: the game
        # does not move even though directional bits remain set. Since this
        # save cannot (and need not) reproduce that glitch, compress those
        # dead frames out of the movement timeline. Otherwise every later
        # turn is taken ~30px too late and the runner wedges under the first
        # southeast seam.
        if idx>=41181:
            idx+=12
        maxidx=max(maxidx,idx)
        if idx<=TAS_END:
            keys=action_keys(idx)
            send.send(keys)
        elif not end_release:
            send.release();end_release=True
            log('tas input end reached',p,'frame',gf,'hp',s.get('hp'))
        now=time.time()
        if now-lastlog>0.5:
            log('tas',idx,'pos',p,'hp',s.get('hp'),'keys',send.held,'mv',s.get('mv'),'frame',gf)
            lastlog=now
        if now-lastshot>5:
            try:drv.shot('runs/devin_swe1/taslive_%d.png'%int(now%100000))
            except Exception:pass
            lastshot=now
        # If the scripted end somehow did not trigger after the TAS stream,
        # resume a conservative eastward weave rather than standing still.
        if idx>TAS_END+90:
            phase=int((now*7))%2
            send.send({'right','down' if phase==0 else 'up'})
        time.sleep(0.006)

def main():
    drv.attach()
    send=Sender()
    try:
        for cycle in range(1,20):
            s=drv.st();room=s.get('room_name')
            log('cycle',cycle,'state',room,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
            if room=='room_gameover':
                send.release();recover_gameover();continue
            if room=='room_water_preundyne':
                if prewalk(send):
                    ok=playback(send)
                    if ok:return 0
                    continue
                continue
            if room=='room_water_undynebridge':
                ok=playback(send)
                if ok:return 0
                continue
            # Beyond the bridge: leave keys released and report success. The
            # caller/orchestrator can continue the next room chain.
            log('unhandled state for taschase',room,drv.pos())
            return 0
        log('taschase cycle limit')
        return 1
    finally:
        send.release()

if __name__=='__main__':
    sys.exit(main())
