import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import mv

def log(*a):print(*a,flush=True)
def stat(tag):
 s=drv.st();log(tag,s.get('room_name'),drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'),'kills',s.get('kills'),'ib',s.get('in_battle'),'objs',s.get('objs'));drv.shot('runs/devin_swe1/%s.png'%tag);return s

def handle():
 r=corenav.handle_blockers()
 if r:log('blocker',r,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'bg',drv.st().get('battlegroup'))
 return r

def push(dx,dy,secs=1.5):
 before=(drv.st().get('room_name'),drv.pos())
 precise.setdir(dx,dy);time.sleep(secs);precise.rel();time.sleep(.15)
 for _ in range(4):
  if not handle():break
 after=(drv.st().get('room_name'),drv.pos())
 log('push',(dx,dy),before,'->',after,'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
 return after

drv.attach();stat('east_start')
# get to horizontal corridor if needed, then east exit
if drv.st().get('room_name')=='room_fire_core5':
 mv('y',120,7);mv('x',285,10);push(1,0,1.8);stat('after_east_push')
# Explore with priority straight/east then north, south, west. Track states, avoid immediate backtracking unless no alternative.
lastback=None
for step in range(30):
 for _ in range(6):
  if not handle():break
 s=drv.st();room=s.get('room_name');p=drv.pos()
 log('step',step,room,p,'hp',s.get('hp'),'plot',s.get('plot'),'kills',s.get('kills'),'objs',s.get('objs'))
 drv.shot('runs/devin_swe1/east_%02d.png'%step)
 if room=='room_gameover' or not room.startswith('room_fire_'):break
 # choose direction order, but don't immediately go back west unless needed
 orders=[[(1,0),(0,-1),(0,1),(-1,0)],[(0,-1),(1,0),(0,1),(-1,0)]][step%2]
 moved=False
 for dx,dy in orders:
  before=(room,p)
  after=push(dx,dy,1.15)
  if after[0]!=room:
   moved=True;break
  # count movement if substantial (at least 12px), but keep trying directions after recording
  if after[1] and before[1] and (abs(after[1][0]-before[1][0])+abs(after[1][1]-before[1][1]))>10:
   moved=True
   # continue pushing same general direction next outer iteration rather than instantly reversing
   break
 if drv.st().get('room_name')=='room_fire_core5':
  stat('east_returned_core5');break
stat('east_end')
