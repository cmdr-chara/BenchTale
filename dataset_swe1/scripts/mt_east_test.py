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
def snap(n):
 obs=drv.env._obs(drv.st());Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+n)
drv.attach();rel();key('right',True);last=None;t0=time.time();lz=0
while time.time()-t0<28:
 s=drv.st();now=time.time()
 if s.get('in_battle'):
  rel();print('battle',s.get('battlegroup'),flush=True);qflee.flee();rel();key('right',True)
 tup=(s.get('room_name'),s.get('px'),s.get('py'),s.get('mv'),s.get('interact'),s.get('dialogue'),s.get('hp'),s.get('plot'),s.get('in_battle'))
 if tup!=last:print('state',round(now-t0,2),tup,flush=True);last=tup
 if s.get('dialogue') or s.get('interact') or s.get('mv')==0:
  key('right',False)
  if now-lz>.5:key('z',True);time.sleep(.07);key('z',False);lz=now
 else:key('right',True)
 if s.get('room_name')!='room_fire_multitile' or (s.get('px') or 0)>1210:
  print('MILESTONE',tup,flush=True);break
 time.sleep(.06)
rel();snap('mt_east_end.png');print('end',drv.st().get('room_name'),drv.pos(),drv.st().get('hp'),drv.st().get('plot'),drv.st().get('kills'),'mv',drv.st().get('mv'),'intr',drv.st().get('interact'),'dlg',drv.st().get('dialogue'),flush=True)
