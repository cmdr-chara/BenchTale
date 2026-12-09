import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise

def log(*a):print(*a,flush=True)
def clear_dialogue(room=None,maxsec=70):
    t0=time.time();n=0;last=None
    while time.time()-t0<maxsec:
        s=drv.st();tup=(s.get('room_name'),s.get('plot'),s.get('interact'),s.get('dialogue'),s.get('choicer'),s.get('mv'),drv.pos())
        if tup!=last:log('dlgstate',tup);last=tup
        if room and s.get('room_name')!=room:return True
        if n and not s.get('interact') and not s.get('dialogue') and not s.get('choicer') and s.get('mv')==1:
            log('dialogue clear');return True
        drv.tap('z',.12);n+=1;time.sleep(.22)
    return False


def wait_room(room,timeout=3):
    t0=time.time()
    while time.time()-t0<timeout:
        if drv.st().get('room_name')==room:return True
        time.sleep(.08)
    return drv.st().get('room_name')==room

def mv(kind,val,timeout=9):
    r=(corenav.move_y if kind=='y' else corenav.move_x)(val,timeout=timeout)
    log('mv',kind,val,'->',r,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    return r

def hotel_to_core_left():
    drv.attach();log('start',drv.st().get('room_name'),drv.pos())
    # leave lobby around west side of central fountain, then use north-west exit
    for kind,val,to in [
        ('x',110,7),('y',360,8),('y',250,8),('x',190,7),('y',112,8),('y',80,6),
    ]:
        if drv.st().get('room_name')!='room_fire_hotellobby':break
        r=mv(kind,val,to)
        if r=='dead':return False
    time.sleep(.2);wait_room('room_fire_precore',3)
    if drv.st().get('room_name')!='room_fire_precore':
        log('precore not reached');return False
    clear_dialogue('room_fire_precore')
    # central bridge north into core1
    for kind,val in [('x',150),('y',250),('y',120),('y',65)]:
        if drv.st().get('room_name')!='room_fire_precore':break
        r=mv(kind,val,8)
        if r=='dead':return False
    time.sleep(.2);wait_room('room_fire_core1',3)
    if drv.st().get('room_name')!='room_fire_core1':
        log('core1 not reached');return False
    clear_dialogue('room_fire_core1')
    # left branch; Madjick trigger normally occurs while pushing north here
    for kind,val in [('y',157),('x',35),('y',82),('y',45)]:
        if drv.st().get('room_name')!='room_fire_core1':break
        r=mv(kind,val,10)
        if r=='dead':return False
    precise.rel();time.sleep(.7)
    log('retrace end',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'ib',drv.ib())
    return drv.st().get('room_name')!='room_gameover'

if __name__=='__main__':
    hotel_to_core_left()
