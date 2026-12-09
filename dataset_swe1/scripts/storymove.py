import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv,precise

def ztap(wait=.38):
    precise.focus();precise.rel();precise.key('z',True);time.sleep(.065);precise.key('z',False);time.sleep(wait)
def st():return drv.st()
def brief():
    s=st();return (s.get('room_name'),drv.pos(),s.get('hp'),s.get('plot'),s.get('kills'),s.get('interact'),s.get('dialogue'),s.get('mv'))
def in_story(s):return s.get('room_name')=='room_storybattle'
def busy(s):return in_story(s) or s.get('interact') not in (0,None) or s.get('mv')==0 or s.get('dialogue') not in (0,None)
def pump_if_busy(s):
    if busy(s):ztap();return True
    return False
def move_x(tx,timeout=45):
    precise.focus();t0=time.time();last=None;still=0
    while time.time()-t0<timeout:
        s=st()
        if pump_if_busy(s):continue
        x,y=drv.pos()
        if x is None:time.sleep(.04);continue
        if abs(x-tx)<=2:precise.rel();time.sleep(.04);return True
        precise.setdir(1 if x<tx else -1,0);time.sleep(.025)
        if x==last:still+=1
        else:still=0;last=x
        if still>80:precise.rel();return False
    precise.rel();return False
def move_y(ty,timeout=45):
    precise.focus();t0=time.time();last=None;still=0
    while time.time()-t0<timeout:
        s=st()
        if pump_if_busy(s):continue
        x,y=drv.pos()
        if y is None:time.sleep(.04);continue
        if abs(y-ty)<=2:precise.rel();time.sleep(.04);return True
        precise.setdir(0,1 if y<ty else -1);time.sleep(.025)
        if y==last:still+=1
        else:still=0;last=y
        if still>80:precise.rel();return False
    precise.rel();return False
def push(dx,dy,secs,room=None):
    precise.focus();precise.setdir(dx,dy);t0=time.time()
    while time.time()-t0<secs:
        s=st()
        if room and s.get('room_name')!=room:break
        if busy(s):precise.rel();ztap();precise.setdir(dx,dy)
        time.sleep(.04)
    precise.rel()
