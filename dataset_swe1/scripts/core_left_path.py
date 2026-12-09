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
def tup(s):return (s.get('room_name'),s.get('px'),s.get('py'),s.get('mv'),s.get('dialogue'),s.get('interact'),s.get('hp'),s.get('plot'),s.get('in_battle'))
def nav(room,tx,ty,tol=6,timeout=20):
 t0=time.time();last=None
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
  st=tup(s)
  if st!=last:print('state',st,flush=True);last=st
  time.sleep(.05)
 rel();return False

drv.attach();print('start',tup(drv.st()),flush=True)
for wp in [(100,85),(38,62)]:
 print('nav',wp,nav('room_fire_core1',*wp,tol=6,timeout=18),drv.pos(),flush=True)
 if drv.st().get('room_name')!='room_fire_core1':break
if drv.st().get('room_name')=='room_fire_core1':
 rel();hm(-1,-1);t0=time.time();last=None
 while time.time()-t0<10:
  s=drv.st();st=tup(s)
  if st!=last:print('pushstate',st,flush=True);last=st
  if s.get('in_battle'):
   rel();qflee.flee();hm(-1,-1)
  if s.get('room_name')!='room_fire_core1':print('ROOMCHANGE',flush=True);break
  time.sleep(.06)
rel();snap('core_left_end.png');print('end',tup(drv.st()),'kills',drv.st().get('kills'),'objs',drv.st().get('objs'),flush=True)
