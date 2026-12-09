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
 except Exception:pass

drv.attach();cur=drv.st().get('room_name')
print('start',cur,drv.pos(),flush=True)
waypoints=[(890,305),(900,20),(900,5)]
wi=0;t0=time.time();lastmove=time.time();lastp=None;logt=0
while time.time()-t0<80 and wi<len(waypoints):
 s=drv.st();room=s.get('room_name')
 if dead():print('DEAD',flush=True);sys.exit(1)
 if room!=cur:
  print('ROOMEXIT',cur,'->',room,'pos',drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'objs',s.get('objs'),flush=True);snap('news_exit_success');sys.exit(0)
 if s.get('in_battle'):
  print('battle',s.get('battlegroup'),'hp',s.get('hp'),flush=True);qflee.flee();print('postbattle',drv.pos(),drv.st().get('hp'),flush=True);continue
 if s.get('dialogue') or s.get('choicer'):
  print('text',(s.get('msg') or '')[-160:],'d',s.get('dialogue'),'c',s.get('choicer'),flush=True);drv.tap('z',.2);time.sleep(.25);continue
 p=drv.pos()
 if p[0] is None:time.sleep(.1);continue
 x,y=p
 if time.time()-logt>2:print('pos',x,y,'wp',waypoints[wi],flush=True);logt=time.time()
 tx,ty=waypoints[wi]
 if abs(x-tx)<=5 and abs(y-ty)<=5:
  print('wp hit',tx,ty,'at',p,flush=True);wi+=1;lastmove=time.time();continue
 keys=[]
 if x<tx-4:keys.append('right')
 elif x>tx+4:keys.append('left')
 if y<ty-4:keys.append('down')
 elif y>ty+4:keys.append('up')
 if not keys:keys=['up'] if wi>=1 else ['right']
 diag(keys,.24)
 if p==lastp and time.time()-lastmove>2:
  print('stuck at',p,'wp',tx,ty,'nudging',flush=True)
  # wall-slide perpendicular based on dominant axis
  if abs(tx-x)>abs(ty-y):diag([keys[0] if keys else 'right','down' if y<320 else 'up'],.3)
  else:diag([keys[-1] if keys else 'up','right'],.3)
  lastmove=time.time()
 elif p!=lastp:
  lastmove=time.time()
 lastp=p
print('END wi',wi,'final',drv.st().get('room_name'),drv.pos(),flush=True);snap('news_route_end')
sys.exit(0 if wi>=len(waypoints) else 3)
