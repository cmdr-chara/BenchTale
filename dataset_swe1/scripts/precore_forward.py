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
def tapz(wait=.3):key('z',True);time.sleep(.075);key('z',False);time.sleep(wait)
def snap(n):
 obs=drv.env._obs(drv.st());Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+n)
def nav(room,tx,ty,tol=6,timeout=20):
 t0=time.time();last=None
 while time.time()-t0<timeout:
  s=drv.st();x,y=drv.pos()
  if s.get('room_name')!=room:rel();return 'roomchange'
  if s.get('in_battle'):
   rel();print('battle flee',s.get('battlegroup'),flush=True);qflee.flee();continue
  if x is None:time.sleep(.06);continue
  if abs(x-tx)<=tol and abs(y-ty)<=tol:rel();return True
  if s.get('mv')==0 or s.get('dialogue') or s.get('interact'):
   rel();tapz(.4)
  else:
   dx=tx-x;dy=ty-y
   if abs(dx)>tol and abs(dy)>tol:hm(1 if dx>0 else -1,1 if dy>0 else -1)
   elif abs(dx)>tol:hm(1 if dx>0 else -1,0)
   else:hm(0,1 if dy>0 else -1)
  tup=(x,y,s.get('mv'),s.get('dialogue'),s.get('interact'))
  if tup!=last:print('pos',tup,flush=True);last=tup
  time.sleep(.05)
 rel();return False

drv.attach();print('start',drv.st().get('room_name'),drv.pos(),flush=True)
print('navdoor',nav('room_fire_precore',150,90,tol=7,timeout=20),flush=True)
# push north until room change
rel();key('up',True);t0=time.time();last=None
while time.time()-t0<14:
 s=drv.st();x,y=drv.pos()
 if s.get('in_battle'):
  rel();print('battle flee',s.get('battlegroup'),flush=True);qflee.flee();key('up',True)
 tup=(s.get('room_name'),x,y,s.get('mv'),s.get('hp'),s.get('plot'),s.get('dialogue'),s.get('interact'))
 if tup!=last:print('state',tup,flush=True);last=tup
 if s.get('room_name')!='room_fire_precore':print('ROOMCHANGE',flush=True);break
 time.sleep(.06)
rel();snap('precore_forward_end.png');print('end',drv.st().get('room_name'),drv.pos(),drv.st().get('hp'),drv.st().get('plot'),drv.st().get('kills'),'objs',drv.st().get('objs'),flush=True)
