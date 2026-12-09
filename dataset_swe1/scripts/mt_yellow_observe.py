import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
from PIL import Image
import numpy as np

def key(k,d):_focus_game();_os_key(k,d)
def tap(k,wait=.2):key(k,True);time.sleep(.07);key(k,False);time.sleep(wait)
def snap(n):
 obs=drv.env._obs(drv.st());Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+n)
drv.attach();tap('right',.15);tap('z',.5)
print('chosen',{k:drv.st().get(k) for k in ['soul_x','soul_y','myfight','interact','dialogue','hp','blt','msg']},flush=True)
last=None;t0=time.time();sn=0
while time.time()-t0<28:
 s=drv.st()
 tup=(s.get('soul_x'),s.get('soul_y'),s.get('myfight'),s.get('interact'),s.get('dialogue'),s.get('hp'),len(s.get('blt') or []),s.get('in_battle'),(s.get('msg') or '')[:45])
 if tup!=last:print('state',round(time.time()-t0,2),tup,flush=True);last=tup
 # advance non-bullet scripted text only if stable and no menu
 if s.get('in_battle') and not (s.get('blt') or []) and s.get('soul_y')!=446 and s.get('myfight')!=1:
  tap('z',.38)
 if s.get('blt') or s.get('myfight')==1:
  print('BULLET_PHASE',s.get('blt'),flush=True);snap('mt_wave_start.png')
  # observe a few seconds without steering, but fire z in case yellow shooter needed
  t1=time.time()
  while time.time()-t1<5:
   tap('z',.08)
   ss=drv.st();print('wave',round(time.time()-t1,2),{k:ss.get(k) for k in ['soul_x','soul_y','myfight','hp','blt']},flush=True)
   time.sleep(.08)
  snap('mt_wave_after5.png');break
 if not s.get('in_battle'):
  print('BATTLE_END',flush=True);snap('mt_end.png');break
 time.sleep(.1)
print('end',{k:drv.st().get(k) for k in ['soul_x','soul_y','myfight','interact','dialogue','hp','plot','in_battle','blt','msg']},flush=True)
