import sys,os,time
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,rlib,nav_direct
from taschase import KEYS

def log(*a): print(*a,flush=True)
def send(keys):
    drv.env.ipc.send_keys({k:(k in keys) for k in KEYS})
def release(): drv.env.ipc.send_keys({k:False for k in KEYS})
def snap(tag):
    try: drv.shot('runs/devin_swe1/f6a_p_%s.png'%tag)
    except Exception as e: log('shoterr',e)
def state(): return drv.st()
def hold(keys,dur,tag,rate=0.035):
    log('HOLD',tag,keys,dur,'pre',drv.pos())
    send(keys); t0=time.time(); last=None
    while time.time()-t0<dur:
        s=state(); p=drv.pos()
        if p!=last:
            log(' %.2f'%(time.time()-t0),p,'mv',s.get('mv'),'in',s.get('interact'),'rm',s.get('room_name'))
            last=p
        if s.get('room_name')!='room_fire6A':
            log('ROOMCHANGE',s.get('room_name'),p); release(); return False
        time.sleep(rate)
    release(); time.sleep(.12)
    s=state(); log('POST',tag,drv.pos(),'mv',s.get('mv'),'in',s.get('interact'))
    snap(tag)
    return s.get('room_name')=='room_fire6A'

def navlog(tx,ty,tol=2,timeout=8,tag='nav'):
    log('NAV',tag,'to',tx,ty,'pre',drv.pos())
    r=nav_direct.nav(tx,ty,tol=tol,timeout=timeout,log=False)
    log('NAVEND',tag,r,'pos',drv.pos())
    snap(tag)
    return r

def waitland(maxt=5):
    t0=time.time();last=None
    while time.time()-t0<maxt:
        s=state();p=drv.pos()
        if p!=last: log(' fly',p,'mv',s.get('mv'),'in',s.get('interact'));last=p
        if time.time()-t0>.5 and s.get('mv')==1 and s.get('interact')==0:
            log('LANDED',p);snap('landed');return p
        if s.get('room_name')!='room_fire6A':log('ROOM in fly',s.get('room_name'));return p
        time.sleep(.03)
    log('land timeout',drv.pos());return drv.pos()

def activate():
    # center-bottom entry then step west into steam column and north onto vent
    navlog(313,130,tol=3,timeout=7,tag='center')
    navlog(280,130,tol=3,timeout=5,tag='ventwest')
    send({'up'});t0=time.time();last=None;hit=False
    while time.time()-t0<2.0:
        s=state();p=drv.pos()
        if p!=last:log(' uppush',p,'mv',s.get('mv'),'in',s.get('interact'));last=p
        if s.get('interact')==1 or s.get('mv')==0:
            hit=True;break
        time.sleep(.03)
    release()
    log('vent hit',hit,'at',drv.pos())
    return waitland()

def main():
    drv.attach();release()
    log('START',state().get('room_name'),drv.pos(),'hp',state().get('hp'),'plot',state().get('plot'),'items',state().get('items_csv'))
    if state().get('room_name')!='room_fire6A':return 2
    p=activate()
    log('ACTIVATION_RESULT',p)
    if not(p[0] and p[0]>330):
        log('activation did not land right; abort');return 3
    # Small clockwise probes from landing. Keep them short so positions reveal ledge geometry.
    seq=[
        ({'right'},.18,'r1'),({'right'},.18,'r2'),({'up'},.18,'u1'),({'right'},.18,'r3'),
        ({'down'},.18,'d1'),({'right'},.18,'r4'),({'right','down'},.22,'rd1'),
        ({'right'},.25,'r5'),({'down'},.25,'d2'),({'right'},.25,'r6'),
        ({'up'},.25,'u2'),({'right','up'},.25,'ru1'),
    ]
    for keys,dur,tag in seq:
        if not hold(keys,dur,tag):return 4
    log('FINAL',state().get('room_name'),drv.pos(),'plot',state().get('plot'),'hp',state().get('hp'),'objs',state().get('objs'))
    return 0
if __name__=='__main__': sys.exit(main())
