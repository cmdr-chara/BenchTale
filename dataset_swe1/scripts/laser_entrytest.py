import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import mv,clear_dialogue

def log(*a):print(*a,flush=True)
drv.attach();log('start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'dlg',drv.st().get('dialogue'),'inter',drv.st().get('interact'))
clear_dialogue('room_fire_core_laserfun',15)
for y in [100,104,109,114,120]:
 if drv.st().get('room_name')!='room_fire_core_laserfun':break
 # reset to platform, then exact row
 mv('x',185,7);mv('y',y,7)
 hp0=drv.st().get('hp');log('rowstart',y,drv.pos(),'hp',hp0)
 # tap/hold east in pulses; if blocked by laser, hp may drop, retreat immediately west after pulse
 for i in range(5):
  precise.setdir(1,0);time.sleep(.35);precise.rel();time.sleep(.08)
  corenav.handle_blockers()
  s=drv.st();log(' pulse',i,'pos',drv.pos(),'hp',s.get('hp'),'dlg',s.get('dialogue'),'inter',s.get('interact'))
  if s.get('hp')<hp0 or (drv.pos()[0] or 0)>240:break
 drv.shot('runs/devin_swe1/laser_entry_%d.png'%y)
log('done',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
