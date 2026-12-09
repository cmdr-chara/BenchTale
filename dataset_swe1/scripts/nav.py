import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key

def fleeif():
    for _ in range(40):
        if drv.st().get('room_name')!='room_battle':return True
        drv.tap('z',0.15);time.sleep(0.25)
        drv.tap('x',0.08);time.sleep(0.1)
        drv.osk('right',0.05);drv.osk('right',0.05);drv.osk('right',0.05)
        drv.tap('z',0.12);time.sleep(0.2)
        drv.osk('down',0.06);drv.tap('z',0.12);time.sleep(0.5)
    return False

def diag(keys,sec):
    for k in keys:_os_key(k,True)
    time.sleep(sec)
    for k in keys:_os_key(k,False)
    time.sleep(0.06)

def nav(tx,ty,tol=3,timeout=45):
    """True-diagonal navigation: holds both keys; walls slide you along."""
    t0=time.time(); last=None; stuck=0; jt=0
    while time.time()-t0<timeout:
        fleeif()
        p=drv.pos()
        if p[0] is None:continue
        x,y=p
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return p
        keys=[]
        if x<tx-tol:keys.append('right')
        elif x>tx+tol:keys.append('left')
        if y<ty-tol:keys.append('down')
        elif y>ty+tol:keys.append('up')
        if not keys:return p
        diag(keys,0.22)
        p2=drv.pos()
        if p2==p:
            stuck+=1
            if stuck>=3:
                jt+=1
                # jitter: try perpendicular directions alternately
                if keys[0] in ('left','right'):
                    perp=['down','up'][jt%2]
                else:
                    perp=['right','left'][jt%2]
                diag([keys[0],perp] if len(keys)==1 else keys,0.15)
                if stuck>=8:
                    # bigger jitter: reverse briefly then retry
                    diag([perp],0.2)
                    stuck=0
        else:
            stuck=0
    return drv.pos()

def route(pts):
    for i,(tx,ty) in enumerate(pts):
        p=nav(tx,ty)
        if p[0] is None:return p
        if abs(p[0]-tx)>8 or abs(p[1]-ty)>8:
            print('wp%d miss target %s got %s'%(i,(tx,ty),p),flush=True)
    return drv.pos()
