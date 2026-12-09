# preundyne: continuous-input anti-bounce east march.
# Rewritten to use the bridge held-key channel: OS focus loss made the old
# pulsed version oscillate forever at the entry seam.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,dead

KEYS=('left','right','up','down','z','x','c','enter','f4','shift','ctrl')

def main():
    drv.attach()
    log('pu continuous start',drv.pos())
    held=None
    def send(keys):
        try:drv.env.ipc.send_keys({k:(k in keys) for k in KEYS})
        except Exception:pass
    def sethold(keys):
        nonlocal held
        keys=tuple(sorted(keys))
        if keys!=held:
            send(keys);held=keys;log('pu hold',keys,'at',drv.pos())
    def release():
        nonlocal held
        if held:
            send(set());held=None
    t0=time.time();bestx=0;lastprog=time.time();lastz=0
    try:
        while time.time()-t0<150:
            s=drv.st();room=s.get('room_name')
            if dead():log('DIED');return 1
            if s.get('in_battle'):
                release();rlib.fleeif();held=None;continue
            if room not in ('room_water_preundyne',None):
                log('ROOM CHANGED',room,drv.pos());return 0
            p=drv.pos()
            if p[0] is None:
                time.sleep(0.05);continue
            x,y=p
            if x>bestx+3:
                bestx=x;lastprog=time.time();log('pu east progress',p,'hp',s.get('hp'))
            # z only if an invisible interaction/typewriter is freezing movement.
            if (s.get('dialogue') or s.get('choicer') or (s.get('mv')==0 and s.get('intr') not in (0,None))) and time.time()-lastz>0.7:
                release();send({'z'});time.sleep(0.12);send(set());held=None;lastz=time.time();continue
            keys={'right'}
            # Entry seam: the save crystal at x220,y60 is physical. Diagonal
            # input cannot slide around it from the spawn lane; step south in
            # pure vertical input first, then east past it. (Measured clean:
            # down y60->78, then right x198->243.)
            if x<245 and y<78:
                keys={'down'}
            elif x<245:
                keys={'right'}
            sethold(keys)
            # If somehow still jammed, alternate diagonal vertical pressure
            # without ever releasing east.
            if time.time()-lastprog>5:
                keys={'right','up'} if 'down' in keys else {'right','down'}
                sethold(keys)
                time.sleep(0.7)
                lastprog=time.time()
            time.sleep(0.04)
        log('pu timeout',drv.pos())
        return 0
    finally:
        release()
if __name__=='__main__':
    sys.exit(main())
