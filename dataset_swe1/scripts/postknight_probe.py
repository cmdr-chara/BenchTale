import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import clear_dialogue,mv,wait_room

def log(*a):print(*a,flush=True)
drv.attach();log('start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
clear_dialogue('room_fire_core_freebattle')
# systematic forward probe: north first, then east/west depending blockage
for kind,val in [('y',120),('y',80),('y',40),('y',5),('x',200),('x',250),('x',100),('x',60)]:
    rm=drv.st().get('room_name')
    if rm!='room_fire_core_freebattle':break
    r=mv(kind,val,10)
    log('probe',kind,val,r,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'ib',drv.ib())
# hold north/east at end to catch transitions
for dx,dy in [(0,-1),(1,0),(1,-1)]:
    precise.setdir(dx,dy);time.sleep(2);precise.rel();time.sleep(.4)
    log('push',dx,dy,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'ib',drv.ib())
drv.shot('runs/devin_swe1/postknight_probe_end.png')
log('end',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'kills',drv.st().get('kills'),'objs',drv.st().get('objs'))
