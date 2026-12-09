import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,precise
from retrace_core import mv,clear_dialogue

def log(*a):print(*a,flush=True)
drv.attach();clear_dialogue('room_fire_core_freebattle')
pts=[]
for side in ['right','left']:
 xs=[220,214,208,200,190] if side=='right' else [80,86,92,100,110]
 for y in [39,45,51,57,63]:
  for x in xs: pts.append((x,y,side))
for x,y,side in pts:
 if drv.st().get('room_name')!='room_fire_core_freebattle':break
 mv('x',x,5);mv('y',y,5)
 for face in [(0,-1),(1,0),(-1,0),(0,1)]:
  precise.setdir(*face);time.sleep(.05);precise.rel();time.sleep(.04)
  hp0=drv.st().get('hp')
  drv.tap('z',.16);time.sleep(.22)
  s=drv.st();hit=s.get('interact') or s.get('dialogue')
  if hit or s.get('hp')!=hp0:
   log('EVENT',side,x,y,'face',face,'pos',drv.pos(),'inter',s.get('interact'),'dlg',s.get('dialogue'),'hp',hp0,'->',s.get('hp'),'plot',s.get('plot'))
   drv.shot('runs/devin_swe1/fb_endpoint_event.png')
   if hit: raise SystemExit
print('done',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
