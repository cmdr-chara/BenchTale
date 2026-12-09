# water12 geometry mapper: drunkard's-walk sweep with position-tagged captures.
import sys,time,random,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,diag,dead

def battlecheck():
    s=drv.st()
    return s.get('in_battle') or s.get('room_name')=='room_battle'

def main():
    drv.attach()
    os.makedirs('runs/devin_swe1/map',exist_ok=True)
    t0=time.time();n=0;lastshot=0
    log('w12map start',drv.pos())
    # long sweeping legs biased to cover ground; change heading on wall-stick
    random.seed(4)
    legs=[(['left'],2.5),(['down'],2.0),(['left'],2.5),(['up'],2.5),(['right'],1.2),
          (['up'],2.5),(['right'],1.5),(['down'],2.5),(['left'],1.5),(['down'],2.0),
          (['right'],2.5),(['up'],2.0),(['left'],2.0),(['down'],1.5),(['up'],2.5),(['right'],2.0)]
    li=0;legstart=time.time()
    while time.time()-t0<420:
        if dead():log('DIED');return 1
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('room_name')!='room_water12':
            log('w12map ROOM CHANGED',drv.st().get('room_name'),drv.pos());return 0
        p=drv.pos()
        if p[0] is not None and time.time()-lastshot>1.3:
            n+=1;lastshot=time.time()
            try:drv.shot('runs/devin_swe1/map/w12_%d_%d_%03d.png'%(p[0],p[1],n))
            except Exception as e:log('shot err',repr(e))
        keys,sec=legs[li%len(legs)]
        st=drv.pos()
        diag(keys,0.4)
        p2=drv.pos()
        stuck = st[0] is not None and p2[0] is not None and abs(p2[0]-st[0])<2 and abs(p2[1]-st[1])<2
        if time.time()-legstart>sec or stuck:
            li+=random.randint(1,3) if stuck else 1
            legstart=time.time()
    log('w12map end',n,'shots',drv.pos())
    return 0
