import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import clear_dialogue

def log(*a):print(*a,flush=True)
def stat(tag):
 s=drv.st();log(tag,'room',s.get('room_name'),'pos',drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'),'kills',s.get('kills'),'dlg',s.get('dialogue'),'inter',s.get('interact'),'ib',s.get('in_battle'),'bg',s.get('battlegroup'),'objs',s.get('objs'))
 if s.get('msg'):log('msg',repr(s.get('msg'))[:1200])
 drv.shot('runs/devin_swe1/%s.png'%tag)
 return s

drv.attach();stat('lc_start')
clear_dialogue('room_fire_core_laserfun',30)
stat('lc_after_dialogue')
# cross current disabled node eastward. Stop on dialogue, hp loss, room change, or nonmovement at a boundary.
last=None;still=0
for i in range(50):
 s0=drv.st();hp0=s0.get('hp');p0=drv.pos();room0=s0.get('room_name')
 if s0.get('in_battle'):
  corenav.handle_blockers();continue
 if s0.get('dialogue') or s0.get('interact'):
  stat('lc_dialog_%02d'%i);clear_dialogue(room0,30);stat('lc_cleared_%02d'%i);continue
 precise.setdir(1,0);time.sleep(.38);precise.rel();time.sleep(.09)
 s=drv.st();p=drv.pos()
 log('east',i,p0,'->',p,'hp',hp0,'->',s.get('hp'),'room',s.get('room_name'),'dlg',s.get('dialogue'),'inter',s.get('interact'),'plot',s.get('plot'))
 if p==last:still+=1
 else:still=0;last=p
 if s.get('hp')<hp0:
  stat('lc_hpdrop_%02d'%i)
  if s.get('hp')<=3:break
 if s.get('room_name')!=room0:
  stat('lc_roomchange_%02d'%i);break
 if still>=5:
  stat('lc_still_%02d'%i);break
stat('lc_end')
