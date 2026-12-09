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
def hold(keys,dur,tag,shot=False):
    log('HOLD',tag,keys,dur,'pre',drv.pos())
    send(keys);ok=observe(dur,tag);release();time.sleep(.12);log('POST',tag,drv.pos())
    if shot:drv.shot('runs/devin_swe1/f6a_%s.png'%tag)
    return ok
def waitland(maxt=5):
    t0=time.time();last=None
    while time.time()-t0<maxt:
        s=drv.st();p=drv.pos()
        if p!=last:log(' fly',p,'mv',s.get('mv'),'in',s.get('interact'));last=p
        if time.time()-t0>.5 and s.get('mv')==1 and s.get('interact')==0:
            log('LAND',p);return p
        time.sleep(.03)
    log('landtimeout',drv.pos());return drv.pos()
def activate_once():
    nav_direct.nav(280,130,tol=3,timeout=6)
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
    t0=time.time()
    while time.time()-t0<8:
        p=drv.pos()
        if p[0] and p[0]>250 and p[1] and 124<=p[1]<=136:return True
        time.sleep(.06)
    log('recover timeout',drv.pos());return False
def activate_right(maxa=8):
    for a in range(maxa):
        p=drv.pos();log('activation attempt',a,'pre',p)
        if p[0] is None:time.sleep(.1);continue
        if not (250<=p[0]<=316 and 124<=p[1]<=136):
            nav_direct.nav(280,130,tol=4,timeout=6)
        p=activate_once()
        log('activation result',p)
        if p[0] and p[0]>330:
            drv.shot('runs/devin_swe1/f6a_rightland.png')
            return p
        if p[0] and p[0]<220:recover_left()
    return None
def center_recover():
    p=drv.pos()
    if p[0] and 250<=p[0]<=316 and 124<=p[1]<=136:return True
    # passive loops usually finish center; if not, first wait briefly then waypoint.
    t0=time.time()
    while time.time()-t0<4:
        p=drv.pos()
        if p[0] and 250<=p[0]<=316 and 124<=p[1]<=136:return True
        time.sleep(.1)
    r=nav_direct.nav(298,130,tol=5,timeout=8)
    log('center nav',r,'pos',drv.pos())
    return r[0]=='ok'
