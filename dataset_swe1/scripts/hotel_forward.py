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
def clear_dialog(timeout=12):
 t0=time.time()
 while time.time()-t0<timeout:
  s=drv.st()
  if s.get('mv')==1 and not s.get('dialogue') and s.get('interact')==0:return True
  tapz(.5);time.sleep(.08)
 return False

def steer(room,tx,ty,tol=6,timeout=15):
 t0=time.time();last=None
 while time.time()-t0<timeout:
  s=drv.st();x,y=drv.pos()
  if s.get('room_name')!=room:rel();return 'roomchange'
  if s.get('in_battle'):rel();qflee.flee();continue
  if x is None:time.sleep(.06);continue
  if abs(x-tx)<=tol and abs(y-ty)<=tol:rel();return True
  if s.get('mv')==0 or s.get('dialogue') or s.get('interact'):
   rel();tapz(.45)
  else:
   dx=tx-x;dy=ty-y
   if abs(dx)>tol and abs(dy)>tol:hm(1 if dx>0 else -1,1 if dy>0 else -1)
   elif abs(dx)>tol:hm(1 if dx>0 else -1,0)
   else:hm(0,1 if dy>0 else -1)
  time.sleep(.05)
 rel();return False

def push(room,dx,dy,timeout=12):
 rel();hm(dx,dy);t0=time.time();last=None
 while time.time()-t0<timeout:
  s=drv.st();x,y=drv.pos()
  tup=(s.get('room_name'),x,y,s.get('mv'),s.get('hp'),s.get('plot'),s.get('dialogue'),s.get('interact'))
  if tup!=last:print('state',tup,flush=True);last=tup
  if s.get('in_battle'):
   rel();qflee.flee();hm(dx,dy)
  if s.get('mv')==0 or s.get('dialogue'):
   if s.get('dialogue'):tapz(.35)
  if s.get('room_name')!=room:rel();return True
  time.sleep(.06)
 rel();return False

drv.attach();print('start',drv.st().get('room_name'),drv.pos(),{k:drv.st().get(k) for k in ['mv','dialogue','interact','hp','plot']},flush=True)
if drv.st().get('interact') or drv.st().get('dialogue') or drv.st().get('mv')==0:
 print('clear',clear_dialog(),flush=True)
# move to east corridor lane y380 then push right through doorC
if drv.st().get('room_name')=='room_fire_hotellobby':
 print('steer eastlane',steer('room_fire_hotellobby',455,380,tol=7,timeout=15),flush=True)
 print('push east',push('room_fire_hotellobby',1,0,timeout=10),flush=True)
print('end',drv.st().get('room_name'),drv.pos(),drv.st().get('hp'),drv.st().get('plot'),drv.st().get('kills'),'objs',drv.st().get('objs'),flush=True)
snap('hotel_forward_end.png')
