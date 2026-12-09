import sys,os,time
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,nav_direct
from taschase import KEYS
def send(keys):drv.env.ipc.send_keys({k:(k in keys) for k in KEYS})
def release():drv.env.ipc.send_keys({k:False for k in KEYS})
def log(*a):print(*a,flush=True)
def observe(dur,tag):
    t0=time.time();last=None
    while time.time()-t0<dur:
        s=drv.st();p=drv.pos()
        if p!=last:log('%s %.2f'%(tag,time.time()-t0),p,'mv',s.get('mv'),'in',s.get('interact'),'rm',s.get('room_name'));last=p
        if s.get('room_name')!='room_fire6A':return False
        time.sleep(.035)
    return True
def hold(keys,dur,tag):
    log('HOLD',tag,keys,dur,'pre',drv.pos())
    send(keys);ok=observe(dur,tag);release();time.sleep(.12);log('POST',tag,drv.pos())
    drv.shot('runs/devin_swe1/f6a_rr_%s.png'%tag)
    return ok
def waitland(maxt=5):
    t0=time.time();last=None
    while time.time()-t0<maxt:
        s=drv.st();p=drv.pos()
        if p!=last:log(' fly',p,'mv',s.get('mv'),'in',s.get('interact'));last=p
        if time.time()-t0>.5 and s.get('mv')==1 and s.get('interact')==0:
            log('LAND',p);drv.shot('runs/devin_swe1/f6a_rr_land.png');return p
        time.sleep(.03)
    return drv.pos()
def activate_once():
    nav_direct.nav(280,130,tol=3,timeout=6)
    log('at vent approach',drv.pos())
    send({'up'});t0=time.time()
    while time.time()-t0<2:
        s=drv.st()
        if s.get('interact')==1 or s.get('mv')==0:break
        time.sleep(.025)
    release()
    return waitland()
def recover_left():
    log('recover left loop')
    hold({'left'},.9,'rec_left')
    t0=time.time();last=None
    while time.time()-t0<7:
        p=drv.pos()
        if p!=last:log(' recpass',p);last=p
        if p[0] and p[0]>250 and p[1] and 124<=p[1]<=136:return True
        time.sleep(.06)
    return True
def main():
    drv.attach();release();log('START',drv.pos())
    right=False
    for a in range(6):
        p=drv.pos();log('attempt',a,'pre',p)
        if not (250<=p[0]<=316 and 124<=p[1]<=136):
            nav_direct.nav(280,130,tol=4,timeout=6)
        p=activate_once()
        log('activation result',p)
        if p[0] and p[0]>330:
            right=True;break
        if p[0] and p[0]<220:
            recover_left()
    if not right:log('NO RIGHT');return 3
    # Walk right only enough to enter the right-side transport geometry, then release and observe.
    hold({'right'},.55,'enter_right')
    observe(6,'passive_right')
    drv.shot('runs/devin_swe1/f6a_rr_passive_end.png')
    log('FINAL',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'objs',drv.st().get('objs'))
    return 0
if __name__=='__main__':sys.exit(main())
