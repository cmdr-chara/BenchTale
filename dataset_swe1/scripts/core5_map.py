import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,precise,corenav
from retrace_core import mv,clear_dialogue

def log(*a):print(*a,flush=True)
drv.attach();clear_dialogue('room_fire_core_freebattle')
# leave south through wide doorway
mv('x',150,5); precise.setdir(0,1);time.sleep(2.0);precise.rel();time.sleep(.5)
s=drv.st();log('after south',s.get('room_name'),drv.pos(),'hp',s.get('hp'),'objs',s.get('objs'))
drv.shot('runs/devin_swe1/core5_entry.png')
# if battle intervene flee
corenav.intervene_battle()
s=drv.st();log('post intervene',s.get('room_name'),drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'),'objs',s.get('objs'))
# coarse occupancy scan at rows/cols in current room, using movement attempts then returning center if possible
if s.get('room_name')=='room_fire_core5':
 # first simple directional extents from a few y rows
 rows=[20,40,60,80,100,120,140,160]
 for y in rows:
  if drv.st().get('room_name')!='room_fire_core5':break
  mv('x',150,6);mv('y',y,6)
  for dx,label in [(-1,'west'),(1,'east')]:
   precise.setdir(dx,0);time.sleep(1.8);precise.rel();time.sleep(.1)
   p=drv.pos();log('extent',y,label,p,'room',drv.st().get('room_name'),'hp',drv.st().get('hp'))
   # return near middle for next direction/row
   if drv.st().get('room_name')=='room_fire_core5':mv('x',150,6);mv('y',y,6)
 drv.shot('runs/devin_swe1/core5_scan_end.png')
 log('done',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'kills',drv.st().get('kills'),'objs',drv.st().get('objs'))
