import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,rlib
from undertale_bench.ipc import _os_key,_focus_game
KEYS=['left','right','up','down']

def log(*a):print(*a,flush=True)
def setkeys(want):
    want=set(want)
    for k in KEYS:_os_key(k,k in want)
def release():setkeys([])
def tapz(wait=.45):
    release();_os_key('z',True);time.sleep(.075);_os_key('z',False);time.sleep(wait)
def handle(room=None):
    s=drv.st()
    if s.get('in_battle') or s.get('room_name')=='room_battle':
        release();log('battle hp',s.get('hp'),'bg',s.get('battlegroup'))
        import qflee
        ok=qflee.flee();log('qflee done',ok,'hp',drv.st().get('hp'),'pos',drv.pos())
        return True
    if room and s.get('room_name')!=room:return 'room'
    if s.get('dialogue') or s.get('choicer'):
        tapz(.55);return True
    return False
def nav(tx,ty,tol=2.5,timeout=10,room=None,tag=''):
    t0=time.time();cur=None;last=None;stall=0;jig=0
    while time.time()-t0<timeout:
        s=drv.st()
        h=handle(room)
        if h=='room':release();return ('room',s.get('room_name'),drv.pos())
        if h:time.sleep(.04);continue
        if s.get('interact') or s.get('mv')==0:
            # non-dialogue script/ride: release and wait briefly
            release();time.sleep(.08);continue
        p=drv.pos();x,y=p
        if x is None:time.sleep(.025);continue
        if abs(x-tx)<=tol and abs(y-ty)<=tol:release();return ('ok',s.get('room_name'),p)
        keys=set()
        if x<tx-tol:keys.add('right')
        elif x>tx+tol:keys.add('left')
        if y<ty-tol:keys.add('down')
        elif y>ty+tol:keys.add('up')
        if p==last:
            stall+=1
            if stall>10:
                jig+=1
                if 'left' in keys or 'right' in keys:keys.add('down' if jig%2 else 'up')
                else:keys.add('right' if jig%2 else 'left')
                if stall>28:stall=0
        else:stall=0
        last=p
        kk=tuple(sorted(keys))
        if kk!=cur:setkeys(keys);cur=kk
        time.sleep(.024)
    release();return ('timeout',drv.st().get('room_name'),drv.pos())
def attach():
    drv.attach();_focus_game();release()
def shot(path):
    import win32gui
    from PIL import Image
    sys.path.insert(0,'env')
    from undertale_bench.window import find_window,grab
    w=find_window()
    if w:Image.fromarray(grab(w[1])).save(path)
