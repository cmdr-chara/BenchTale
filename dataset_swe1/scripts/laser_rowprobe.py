import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import mv

def log(*a):print(*a,flush=True)
drv.attach();log('start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
for y in [82,90,100,110,120,130,140,150,160]:
 if drv.st().get('room_name')!='room_fire_core_laserfun':break
 # retreat to start platform x190 first
 mv('x',185,6);mv('y',y,6)
 hp0=drv.st().get('hp');x0=drv.pos()
 precise.setdir(1,0);time.sleep(.8);precise.rel();time.sleep(.12)
 corenav.handle_blockers()
 p=drv.pos();s=drv.st()
 log('row',y,'start',x0,'end',p,'hp',hp0,'->',s.get('hp'),'room',s.get('room_name'))
 drv.shot('runs/devin_swe1/laser_row_%d.png'%y)
log('done',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
