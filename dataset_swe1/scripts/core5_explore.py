import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import mv,clear_dialogue

def log(*a):print(*a,flush=True)
def stat(tag):
 s=drv.st();log(tag,s.get('room_name'),drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'),'kills',s.get('kills'),'ib',s.get('in_battle'),'objs',s.get('objs'));drv.shot('runs/devin_swe1/%s.png'%tag);return s

def go(room,kind,val,timeout=9):
 if drv.st().get('room_name')!=room:return False
 r=mv(kind,val,timeout)
 if r=='dead':raise SystemExit('dead')
 return r

drv.attach();stat('core5_start')
# move down into horizontal corridor then west exit
if drv.st().get('room_name')=='room_fire_core5':
 go('room_fire_core5','y',120,8)
 go('room_fire_core5','x',20,10)
 precise.setdir(-1,0);time.sleep(2.0);precise.rel();time.sleep(.5)
 stat('after_west_push')
# if new room, wander forward using directional probes, preferring straight/west then north/south alternatives
seen=[]
for step in range(20):
 s=drv.st();room=s.get('room_name')
 if room=='room_gameover':log('GAMEOVER');break
 if s.get('in_battle'):
  corenav.handle_blockers();continue
 if s.get('dialogue') or s.get('interact') or s.get('choicer'):
  corenav.handle_blockers();continue
 p=drv.pos();log('explore step',step,room,p,'hp',s.get('hp'),'plot',s.get('plot'),'objs',s.get('objs'))
 drv.shot('runs/devin_swe1/explore_%02d.png'%step)
 if not room.startswith('room_fire_'):break
 # generic push west, then north/east/south depending stuck; short pushes expose transitions/branches
 tried=[]
 for label,dx,dy in [('W',-1,0),('N',0,-1),('S',0,1),('E',1,0)]:
  before=(drv.st().get('room_name'),drv.pos())
  precise.setdir(dx,dy);time.sleep(1.25);precise.rel();time.sleep(.12)
  corenav.handle_blockers()
  after=(drv.st().get('room_name'),drv.pos())
  log('push',label,before,'->',after,'hp',drv.st().get('hp'))
  if after[0]!=before[0]:
   break
  # meaningful movement counts too, but if looped revisit eventually try next anyway
  tried.append(label)
 # stop if returned core5 or reached non-fire unexpected handled next iteration
 if drv.st().get('room_name')=='room_fire_core5':
  stat('returned_core5');break
stat('explore_end')
