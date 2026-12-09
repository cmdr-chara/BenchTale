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
def tapz(wait=.35):key('z',True);time.sleep(.08);key('z',False);time.sleep(wait)
def snap(n):
 obs=drv.env._obs(drv.st());Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+n)
drv.attach();last=None;t0=time.time();lz=0
while time.time()-t0<45:
 s=drv.st();now=time.time()
 tup=(s.get('room_name'),s.get('px'),s.get('py'),s.get('mv'),s.get('interact'),s.get('dialogue'),s.get('hp'),s.get('plot'),s.get('in_battle'))
 if tup!=last:print('state',tup,flush=True);last=tup
 if s.get('in_battle'):
  print('random/battle',s.get('battlegroup'),flush=True);qflee.flee()
 if s.get('dialogue') or s.get('interact') in (1,3,5) or s.get('mv')==0:
  rel()
  if now-lz>.45:tapz(.25);lz=now
 elif s.get('mv')==1:
  print('CONTROL',drv.pos(),flush=True);snap('mt_after_control.png');break
 if not s.get('in_battle') and s.get('mv')==1 and not s.get('dialogue') and s.get('interact')==0:
  break
 time.sleep(.09)
rel();print('end',drv.st().get('room_name'),drv.pos(),drv.st().get('hp'),drv.st().get('plot'),drv.st().get('kills'),'mv',drv.st().get('mv'),'dlg',drv.st().get('dialogue'),'intr',drv.st().get('interact'),flush=True)
