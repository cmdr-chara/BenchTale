# small reusable direct-memory waypoint navigator for this run
import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,rlib
from taschase import KEYS

def keyset(keys):
    d={k:False for k in KEYS}
    for k in keys:d[k]=True
    drv.env.ipc.send_keys(d)
def release():drv.env.ipc.send_keys({k:False for k in KEYS})
def tap(k,w=.18):
    keyset([k]);time.sleep(.055);release();time.sleep(w)
def nav(tx,ty,tol=4,timeout=25,log=False):
    t0=time.time();cur=None;last=None;stall=0;jig=0
    while time.time()-t0<timeout:
        s=drv.st();rm=s.get('room_name')
        if rm=='room_gameover':release();return ('dead',drv.pos())
        if s.get('in_battle') or rm=='room_battle':
            release();rlib.flee2();continue
        if s.get('dialogue') or s.get('choicer'):
            release();tap('z',.2);continue
        p=drv.pos()
        if p[0] is None:time.sleep(.03);continue
        x,y=p
        if abs(x-tx)<=tol and abs(y-ty)<=tol:
            release();return ('ok',p)
        keys=set()
        if x<tx-tol:keys.add('right')
        elif x>tx+tol:keys.add('left')
        if y<ty-tol:keys.add('down')
        elif y>ty+tol:keys.add('up')
        if p==last:
            stall+=1
            if stall>8:
                jig+=1
                # perpendicular nudge, alternating; useful for narrow rock lips
                if 'left' in keys or 'right' in keys:keys.add('down' if jig%2 else 'up')
                else:keys.add('right' if jig%2 else 'left')
                if stall>20:stall=0
        else:stall=0
        last=p
        kk=tuple(sorted(keys))
        if kk!=cur:keyset(keys);cur=kk
        if log and int((time.time()-t0)*10)%10==0:print('nav',p,'->',tx,ty,keys)
        time.sleep(.022)
    release();return ('timeout',drv.pos())
def way(points,tol=4,timeout=25):
    for p in points:
        r=nav(p[0],p[1],tol,timeout)
        print('wp',p,r)
        if r[0]!='ok':return r
    return ('ok',drv.pos())
