import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,qflee
from undertale_bench.ipc import _os_key,_focus_game
from PIL import Image
import numpy as np

def key(k,d):_focus_game();_os_key(k,d)
def rel():
 for k in ('left','right','up','down'):key(k,False)
def hm(dx,dy):key('left',dx<0);key('right',dx>0);key('up',dy<0);key('down',dy>0)
def tapz(wait=.25):key('z',True);time.sleep(.075);key('z',False);time.sleep(wait)
def snap(n):
 obs=drv.env._obs(drv.st());Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+n)
def statestr(s):return (s.get('room_name'),s.get('px'),s.get('py'),s.get('mv'),s.get('dialogue'),s.get('interact'),s.get('hp'),s.get('plot'),s.get('in_battle'))
def clear_dialog(timeout=15):
 t0=time.time()
 while time.time()-t0<timeout:
  s=drv.st()
  if s.get('mv')==1 and not s.get('dialogue') and not s.get('interact'):return True
  tapz(.52)
 return False
def nav(room,tx,ty,tol=5,timeout=20):
 t0=time.time();last=None;stall=0;lp=None
 while time.time()-t0<timeout:
  s=drv.st();x,y=drv.pos()
  if s.get('in_battle'):
   rel();print('battle flee',s.get('battlegroup'),flush=True);qflee.flee();continue
  if s.get('room_name')!=room:rel();return 'roomchange'
  if x is None:time.sleep(.06);continue
  if abs(x-tx)<=tol and abs(y-ty)<=tol:rel();return True
  if s.get('mv')==0 or s.get('dialogue') or s.get('interact'):
   rel();tapz(.45)
  else:
   dx=tx-x;dy=ty-y
   if abs(dx)>tol and abs(dy)>tol:hm(1 if dx>0 else -1,1 if dy>0 else -1)
   elif abs(dx)>tol:hm(1 if dx>0 else -1,0)
   else:hm(0,1 if dy>0 else -1)
  tup=(x,y)
  if tup==lp:stall+=1
  else:stall=0;lp=tup
  if stall>80:
   # wiggle perpendicular once when collision-stalled
   rel();key('down' if ty<y else 'up',True);time.sleep(.12);key('down' if ty<y else 'up',False);stall=0
  st=statestr(s)
  if st!=last:print('state',st,flush=True);last=st
  time.sleep(.045)
 rel();return False

drv.attach();print('start',statestr(drv.st()),flush=True)
if drv.st().get('dialogue') or drv.st().get('interact') or drv.st().get('mv')==0:print('clear',clear_dialog(),flush=True)
# Alphys: go right and keep heading up. Waypoints toward upper-right door.
for wp in [(210,80),(265,60)]:
 print('nav',wp,nav('room_fire_core1',*wp,tol=5,timeout=18),drv.pos(),flush=True)
 if drv.st().get('room_name')!='room_fire_core1':break
# pressure east/up at exit if still here
if drv.st().get('room_name')=='room_fire_core1':
 rel();hm(1,-1);t0=time.time();last=None
 while time.time()-t0<10:
  s=drv.st();st=statestr(s)
  if st!=last:print('pushstate',st,flush=True);last=st
  if s.get('in_battle'):
   rel();qflee.flee();hm(1,-1)
  if s.get('room_name')!='room_fire_core1':print('ROOMCHANGE',flush=True);break
  time.sleep(.06)
rel();snap('core_right_end.png');print('end',statestr(drv.st()),'kills',drv.st().get('kills'),'objs',drv.st().get('objs'),flush=True)
