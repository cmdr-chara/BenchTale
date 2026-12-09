import sys,time,json
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from taschase import KEYS
drv.attach()
def keyset(**kw):
 d={k:False for k in KEYS};d.update(kw);drv.env.ipc.send_keys(d)
def tap(k,h=.06,w=.12):
 keyset(**{k:True});time.sleep(h);keyset();time.sleep(w)
def green_count():
 obs=drv.env._obs(drv.env.ipc.wait_state(timeout=5));a=obs['screen']
 return int(((a[:,:,1]>180)&(a[:,:,0]<100)&(a[:,:,2]<120)).sum())
def move_to(tx,ty,timeout=2.5):
 t0=time.time();cur=None
 while time.time()-t0<timeout:
  s=drv.st();x=s.get('soul_x');y=s.get('soul_y')
  if x is None or y is None:break
  keys=set()
  if x<tx-2:keys.add('right')
  elif x>tx+2:keys.add('left')
  if y<ty-2:keys.add('down')
  elif y>ty+2:keys.add('up')
  if not keys:break
  kk=tuple(sorted(keys))
  if kk!=cur:
   d={k:False for k in KEYS}
   for k in kk:d[k]=True
   drv.env.ipc.send_keys(d);cur=kk
  time.sleep(.008)
 keyset()
 print('move end',drv.st().get('soul_x'),drv.st().get('soul_y'))
print('start',{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle']},'green',green_count())
# choose ACT -> Mettaton -> Check from main menu
for k,wt in [('z',.35),('z',.35),('z',.7)]:
 tap(k);time.sleep(wt)
 print('sel',k,{x:drv.st().get(x) for x in ['soul_x','soul_y','hp']})
# advance until choices appear (green boxes) or 12 sec
seen=0;t0=time.time();lastz=0
while time.time()-t0<12:
 gc=green_count();s=drv.st()
 if gc>100:
  seen+=1
  if seen>=2:break
 else:seen=0
 if time.time()-lastz>.25:
  tap('z');lastz=time.time()
 time.sleep(.04)
print('preanswer',{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle']},'green',green_count())
drv.shot('runs/devin_swe1/quiz_before_b.png')
# B target top-right letter
move_to(383,280,2.5)
time.sleep(.8)
print('postanswer',{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle']},'green',green_count())
drv.shot('runs/devin_swe1/quiz_after_b.png')
keyset()
