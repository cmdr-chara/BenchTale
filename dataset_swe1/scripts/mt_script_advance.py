import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
from PIL import Image
import numpy as np

def key(k,d):_focus_game();_os_key(k,d)
def tap(k,wait=.25):key(k,True);time.sleep(.075);key(k,False);time.sleep(wait)
def snap(name):
 obs=drv.env._obs(drv.st());Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+name)
drv.attach();lastmsg=None;stable=0;t0=time.time();sn=0
while time.time()-t0<75:
 s=drv.st();msg=s.get('msg') or ''
 tup=(s.get('soul_x'),s.get('soul_y'),s.get('myfight'),s.get('interact'),s.get('dialogue'),s.get('hp'),len(s.get('blt') or []),s.get('in_battle'),msg[:50])
 print('state',tup,flush=True) if tup!=lastmsg else None
 if tup!=lastmsg:
  lastmsg=tup;stable=0
 # advance script text while no menu and no bullets
 if s.get('in_battle') and not (s.get('blt') or []) and s.get('soul_y')!=446:
  tap('z',.42)
 elif s.get('blt') or s.get('myfight')==1:
  print('BULLET_PHASE',s.get('blt'),flush=True);snap('mt_bulletphase.png');break
 elif s.get('soul_y')==446:
  print('MENU_RETURNED',s.get('soul_x'),flush=True);snap('mt_menu_returned.png');break
 elif not s.get('in_battle'):
  print('BATTLE_END',flush=True);snap('mt_battle_end.png');break
 if int(time.time()-t0)//10>=sn:
  snap(f'mt_script{sn}.png');sn+=1
 time.sleep(.12)
print('end',{k:drv.st().get(k) for k in ['soul_x','soul_y','myfight','interact','dialogue','hp','plot','in_battle','blt','msg']},flush=True)
