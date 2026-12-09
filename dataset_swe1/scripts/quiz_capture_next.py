import sys,time,os
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from taschase import KEYS
from PIL import Image
from undertale_bench import suspend as susp
drv.attach()
def keyset(**kw):
 d={k:False for k in KEYS};d.update(kw);drv.env.ipc.send_keys(d)
def tap(k,h=.06,w=.12):
 keyset(**{k:True});time.sleep(h);keyset();time.sleep(w)
def obs():
 return drv.env._obs(drv.env.ipc.wait_state(timeout=5))
def green_count(a):
 return int(((a[:,:,1]>180)&(a[:,:,0]<100)&(a[:,:,2]<120)).sum())
print('start',{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle']})
# ACT -> Mettaton -> Check
for k,wt in [('z',.32),('z',.32),('z',.55)]:
 tap(k);time.sleep(wt)
# Advance text until green choices are visible.
t0=time.time();lastz=0;best=None;gc=0
while time.time()-t0<14:
 o=obs();a=o['screen'];gc=green_count(a)
 if gc>200:
  best=a.copy();break
 if time.time()-lastz>.22:
  tap('z');lastz=time.time()
 time.sleep(.025)
keyset()
if best is None:
 print('no choices green',gc,{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle']})
 drv.shot('runs/devin_swe1/quiz_capture_failed.png')
else:
 Image.fromarray(best).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/quiz_qnext_paused.png')
 s=drv.st();print('captured green',gc,{k:s.get(k) for k in ['hp','soul_x','soul_y','frame']})
 susp.suspend(drv.env._pid)
 print('SUSPENDED')
