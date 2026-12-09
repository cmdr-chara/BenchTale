import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,qflee
from rlib import diag,dead
from PIL import Image
import numpy as np

def snap(name):
 try:
  obs=drv.env._obs(drv.env.ipc.wait_state(timeout=3))
  Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').save('runs/devin_swe1/'+name+'.png')
 except Exception as e:print('snap err',e,flush=True)

drv.attach();print('start',drv.st().get('room_name'),drv.pos(),drv.st().get('objs'),flush=True)
t0=time.time();cur=drv.st().get('room_name');minx=9999;logt=0;mode='west';mode_t=time.time()
while time.time()-t0<75:
 s=drv.st();room=s.get('room_name')
 if dead():print('DEAD',flush=True);sys.exit(1)
 if room!=cur:
  print('ROOMEXIT',cur,'->',room,'pos',drv.pos(),'objs',s.get('objs'),flush=True);snap('boys_probe_exit');sys.exit(0)
 if s.get('in_battle'):
  print('battle',s.get('battlegroup'),flush=True);qflee.flee();continue
 if s.get('dialogue') or s.get('choicer'):
  print('text',(s.get('msg') or '')[-160:],'dialogue',s.get('dialogue'),'choicer',s.get('choicer'),flush=True)
  drv.tap('z',.2);time.sleep(.25);continue
 p=drv.pos()
 if p[0] is None:time.sleep(.1);continue
 x,y=p;minx=min(minx,x)
 if time.time()-logt>2:
  print('pos',x,y,'minx',minx,'mode',mode,'mv',s.get('mv'),flush=True);logt=time.time()
 # Westward exploration with gentle centering in lower corridor y320-340.
 keys=[]
 if mode=='west':
  keys=['left']
  if y<318:keys.append('down')
  elif y>344:keys.append('up')
 elif mode=='up':keys=['up','left']
 elif mode=='down':keys=['down','left']
 elif mode=='uponly':keys=['up']
 diag(keys,.26)
 p2=drv.pos()
 # if pinned around x175-200 or far left, test vertical seams periodically
 if time.time()-mode_t>5:
  if mode=='west':mode='up'
  elif mode=='up':mode='down'
  elif mode=='down':mode='uponly'
  else:mode='west'
  mode_t=time.time();print('switch mode',mode,'at',p2,flush=True)
 if x<55:
  snap('boys_farleft')
print('TIMEOUT',drv.st().get('room_name'),drv.pos(),'minx',minx,flush=True);snap('boys_probe_timeout');sys.exit(3)
