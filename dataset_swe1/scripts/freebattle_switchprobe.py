import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,precise
from retrace_core import mv,clear_dialogue

def log(*a):print(*a,flush=True)
drv.attach();clear_dialogue('room_fire_core_freebattle')
for y in [68,72,76,60,64,80]:
 for x in [150,140,160,130,170]:
  if drv.st().get('room_name')!='room_fire_core_freebattle':break
  mv('x',x,5);mv('y',y,5)
  # face up without intentionally entering the red field, then z
  precise.setdir(0,-1);time.sleep(.08);precise.rel();time.sleep(.08)
  before=(drv.st().get('interact'),drv.st().get('dialogue'),drv.st().get('hp'))
  drv.tap('z',.2);time.sleep(.35)
  s=drv.st();after=(s.get('interact'),s.get('dialogue'),s.get('hp'))
  log('try',x,y,'pos',drv.pos(),'before',before,'after',after,'plot',s.get('plot'),'objs',s.get('objs'))
  drv.shot('runs/devin_swe1/fb_sw_%d_%d.png'%(x,y))
  if s.get('interact') or s.get('dialogue'):
   log('HIT interaction',x,y);clear_dialogue('room_fire_core_freebattle',25);drv.shot('runs/devin_swe1/fb_after_interact.png');raise SystemExit
log('done',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
