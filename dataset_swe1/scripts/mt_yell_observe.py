import sys,time,json
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
from PIL import Image
import numpy as np

def key(k,d):_focus_game();_os_key(k,d)
def tap(k,wait=.22):key(k,True);time.sleep(.07);key(k,False);time.sleep(wait)
def snap(name):
 try:
  obs=drv.env._obs(drv.st());Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+name)
 except Exception as e: print('snaperr',e,flush=True)
drv.attach()
# choose Yell from Check/Yell: right then z
tap('right',.2);tap('z',.4)
print('chosen', {k:drv.st().get(k) for k in ['soul_x','soul_y','myfight','interact','dialogue','hp','blt','msg']},flush=True)
last=None;t0=time.time();ns=0
while time.time()-t0<18:
 s=drv.st();t=round(time.time()-t0,2)
 tup=(s.get('soul_x'),s.get('soul_y'),s.get('myfight'),s.get('interact'),s.get('dialogue'),s.get('hp'),len(s.get('blt') or []),s.get('in_battle'))
 if tup!=last:
  print('t',t,'state',tup,'msgtail',repr((s.get('msg') or '')[-80:]),flush=True);last=tup
 if time.time()-t0>ns:
  snap(f'mt_obs{ns}.png');ns+=3
 time.sleep(.12)
print('end',{k:drv.st().get(k) for k in ['soul_x','soul_y','myfight','interact','dialogue','hp','plot','in_battle','blt','msg']},flush=True)
