# undynebridge: NON-STOP east runner.
# Operator-verified mechanics: fastbattle microsegments are only punishments
# for overworld spear hits. Tracking spears land behind a continuously moving
# target. The losing implementation pulsed keys and stopped to scan; this one
# keeps the commanded key state held through the bridge input channel.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,dead

KEYS=('left','right','up','down','z','x','c','enter','f4','shift','ctrl')

def main():
    drv.attach()
    log('bridgepush CONTINUOUS start',drv.pos(),'hp',drv.st().get('hp'))
    held=None
    def sethold(keys):
        nonlocal held
        keys=tuple(sorted(keys))
        if keys==held:return
        d={k:(k in keys) for k in KEYS}
        try:drv.env.ipc.send_keys(d)
        except Exception as e:log('send_keys err',repr(e))
        held=keys
        log('hold',keys,'at',drv.pos())
    def release():
        nonlocal held
        if held:
            try:drv.env.ipc.send_keys({k:False for k in KEYS})
            except Exception:pass
            held=None
    t0=time.time();bestx=0;lastlog=0;lastpos=None;lastprog=time.time();ne_phase=False
    try:
        while time.time()-t0<150:
            s=drv.st()
            room=s.get('room_name')
            if dead():
                log('DIED');return 1
            if room=='room_fastbattle' or rlib.in_spearseg(s):
                # A spear connected. Release overworld motion completely, survive
                # the penalty, then instantly resume forward motion on return.
                release()
                log('fastbattle penalty hp',s.get('hp'),'bestx',bestx)
                rlib.fastbattle_dodge_gap()
                held=None
                continue
            if s.get('in_battle'):
                release();rlib.fleeif();held=None;continue
            if room is None:
                time.sleep(0.03);continue
            if room!='room_water_undynebridge':
                log('ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'))
                return 0
            p=drv.pos()
            if p[0] is None:
                time.sleep(0.03);continue
            x,y=p
            if x>bestx:
                bestx=x;lastprog=time.time()
                log('east progress',p,'hp',s.get('hp'),'frame',s.get('frame'))
            elif x!=lastpos:
                lastprog=time.time()
            # Continuous east is the defense. The only vertical input is the
            # known zigzag descent at the end of the upper bridge; even there
            # east remains held so the tracking spears keep trailing behind.
            keys={'right'}
            if x>=560 and y<188:
                keys.add('down')
            # If collision or momentum carries us above/below the lower-plank
            # lane after the descent, correct while continuing east. These are
            # lane holds, not scans; they never release east.
            # As soon as the first descent reaches the lower lane, commit to
            # a continuous SE diagonal. This must be a LATCHED phase: making
            # the vertical input conditional on the lane edge oscillates and
            # cancels the descent before it even starts. The upper lane was
            # fully probed to the x743 obstruction (y98-104); the screenshot
            # and door telemetry instead indicate a lower/southern route.
            if x>=595 and y>=188:
                ne_phase=True
            if ne_phase:
                keys.add('down')
            sethold(keys)
            now=time.time()
            if now-lastlog>0.7:
                log('run',p,'hp',s.get('hp'),'mv',s.get('mv'),'cs',s.get('cs'),'tr',s.get('tr'),'tryr',s.get('tryr'))
                lastlog=now
            time.sleep(0.025)
        log('bridgepush timeout',drv.pos(),'bestx',bestx)
        return 0
    finally:
        release()

if __name__=='__main__':
    sys.exit(main())
