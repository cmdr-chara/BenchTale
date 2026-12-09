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
def tup(s):return (s.get('room_name'),s.get('px'),s.get('py'),s.get('mv'),s.get('dialogue'),s.get('interact'),s.get('hp'),s.get('plot'),s.get('in_battle'))
drv.attach();print('start',tup(drv.st()),flush=True)
# clear entry phone
lz=0;t0=time.time();last=None
while time.time()-t0<45:
 s=drv.st();now=time.time()
 if s.get('in_battle'):
  rel();print('battle flee',s.get('battlegroup'),flush=True);qflee.flee()
 if s.get('room_name')!='room_fire_core3':print('ROOMCHANGE',s.get('room_name'),flush=True);break
 x,y=drv.pos()
 st=tup(s)
 if st!=last:print('state',round(now-t0,1),st,flush=True);last=st
 if s.get('dialogue') or s.get('interact') or s.get('mv')==0:
  rel()
  if now-lz>.65:tapz(.35);lz=now
 elif x is not None:
  # drift to central x150 while ascending; use diagonals but tolerate broad lane
  if x<135:hm(1,-1)
  elif x>165:hm(-1,-1)
  else:hm(0,-1)
 time.sleep(.055)
rel();snap('core3_north_end.png');print('end',tup(drv.st()),'kills',drv.st().get('kills'),'objs',drv.st().get('objs'),flush=True)
