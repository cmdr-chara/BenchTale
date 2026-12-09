import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv,precise

def ztap(wait=.22):
    precise.focus();precise.rel();precise.key('z',True);time.sleep(.065);precise.key('z',False);time.sleep(wait)
def state():
    s=drv.st();return s
def brief(s=None):
    s=s or state();return (s.get('room_name'),drv.pos(),s.get('hp'),s.get('plot'),s.get('kills'),s.get('interact'),s.get('dialogue'),s.get('mv'))
def storylike(s):
    return s.get('room_name')=='room_storybattle' or s.get('interact') not in (0,None) or s.get('mv')==0 or s.get('dialogue') not in (0,None)
def move_x(tx,timeout=25,tag=''):
    precise.focus();t0=time.time();last=None;still=0;stories=0
    while time.time()-t0<timeout:
        s=state();x,y=drv.pos()
        if x is None:time.sleep(.05);continue
        if storylike(s):
            stories+=1;ztap();continue
        if abs(x-tx)<=2:precise.rel();time.sleep(.04);return True,stories
        precise.setdir(1 if x<tx else -1,0);time.sleep(.025)
        if x==last:still+=1
        else:still=0;last=x
        if still>70:precise.rel();return False,stories
    precise.rel();return False,stories
def move_y(ty,timeout=25,tag=''):
    precise.focus();t0=time.time();last=None;still=0;stories=0
    while time.time()-t0<timeout:
        s=state();x,y=drv.pos()
        if y is None:time.sleep(.05);continue
        if storylike(s):
            stories+=1;ztap();continue
        if abs(y-ty)<=2:precise.rel();time.sleep(.04);return True,stories
        precise.setdir(0,1 if y<ty else -1);time.sleep(.025)
        if y==last:still+=1
        else:still=0;last=y
        if still>70:precise.rel();return False,stories
    precise.rel();return False,stories

def push(dx,dy,secs,until_room=None):
    precise.focus();precise.setdir(dx,dy);t0=time.time()
    while time.time()-t0<secs:
        s=state()
        if until_room and s.get('room_name')!=until_room:break
        if storylike(s):precise.rel();ztap();precise.setdir(dx,dy)
        time.sleep(.04)
    precise.rel()

drv.attach();precise.rel();print('start',brief(),flush=True)
# asghouse2: use the clear lane above the table; two directed story encounters are mandatory.
print('lane',move_y(112,timeout=8),brief(),flush=True)
print('west1',move_x(70,timeout=35),brief(),flush=True)
# after first encounter, walk back right to trigger the paired second encounter
print('easttrigger',move_x(190,timeout=35),brief(),flush=True)
# now go west/north toward kitchen door
print('west2',move_x(58,timeout=35),brief(),flush=True)
print('northdoor',move_y(5,timeout=12),brief(),flush=True)
push(0,-1,4,until_room='room_asghouse2')
print('final',brief(),flush=True)
