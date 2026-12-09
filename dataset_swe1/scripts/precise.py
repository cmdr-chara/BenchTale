import time,sys
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
DIRS=('left','right','up','down')
def key(k,d):
    _os_key(k,d)
def rel():
    for k in DIRS:key(k,False)
def setdir(dx=0,dy=0):
    key('left',dx<0);key('right',dx>0);key('up',dy<0);key('down',dy>0)
def focus():_focus_game()
def move_x(tx,tol=2,timeout=5,log=False):
    focus();t0=time.time();last=None;still=0
    while time.time()-t0<timeout:
        x,y=drv.pos()
        if x is None:time.sleep(.03);continue
        if abs(x-tx)<=tol:rel();time.sleep(.03);return True
        setdir(1 if x<tx else -1,0)
        time.sleep(.018)
        if last==x:still+=1
        else:still=0;last=x
        if still>45:rel();return False
    rel();return False
def move_y(ty,tol=2,timeout=5,log=False):
    focus();t0=time.time();last=None;still=0
    while time.time()-t0<timeout:
        x,y=drv.pos()
        if y is None:time.sleep(.03);continue
        if abs(y-ty)<=tol:rel();time.sleep(.03);return True
        setdir(0,1 if y<ty else -1)
        time.sleep(.018)
        if last==y:still+=1
        else:still=0;last=y
        if still>45:rel();return False
    rel();return False
def waypoint(tx,ty,xtol=2,ytol=2,timeout=8):
    # axis-separated movement; x first then y, then small correction pass
    ok1=move_x(tx,xtol,timeout)
    ok2=move_y(ty,ytol,timeout)
    if abs((drv.pos()[0] or 0)-tx)>xtol+1:ok1=move_x(tx,xtol,timeout)
    return ok1 and ok2
