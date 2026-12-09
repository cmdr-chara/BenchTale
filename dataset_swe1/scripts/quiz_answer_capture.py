import sys,time,os
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from taschase import KEYS
from PIL import Image
from undertale_bench import suspend as susp

LETTER={'A':(260,280),'B':(383,280),'C':(260,357),'D':(383,357)}
letter=sys.argv[1] if len(sys.argv)>1 else 'D'
out=sys.argv[2] if len(sys.argv)>2 else 'runs/devin_swe1/quiz_qnext_paused.png'
drv.attach()  # force-resumes a previously paused game
def keyset(**kw):
 d={k:False for k in KEYS};d.update(kw);drv.env.ipc.send_keys(d)
def tap(k,h=.06,w=.12):
 keyset(**{k:True});time.sleep(h);keyset();time.sleep(w)
def obs():return drv.env._obs(drv.env.ipc.wait_state(timeout=5))
def green_count(a):return int(((a[:,:,1]>180)&(a[:,:,0]<100)&(a[:,:,2]<120)).sum())
def move_to(tx,ty,timeout=2.2):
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
  time.sleep(.006)
 keyset()
print('start answer',letter,{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle']})
move_to(*LETTER[letter])
print('after move',{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle']})
# wait for turn resolution and return to main menu; tap z through reaction text if needed
t0=time.time();lastz=0
while time.time()-t0<10:
 s=drv.st();sx=s.get('soul_x');sy=s.get('soul_y')
 if sy==446 and sx in (40,193,353,508):break
 if time.time()-lastz>.45:tap('z');lastz=time.time()
 time.sleep(.05)
print('menu?',{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle','room_name']})
# If still in battle at menu, initiate next turn: ACT -> Mettaton -> Check.
s=drv.st()
if s.get('in_battle') and s.get('soul_y')==446:
 # ensure ACT selected; normally cursor memory keeps it there, but correct if needed
 if s.get('soul_x')!=193:
  # move horizontally toward ACT crudely
  while drv.st().get('soul_x') not in (193,None):
   x=drv.st().get('soul_x')
   if x is None or x==193:break
   tap('right' if x<193 else 'left');time.sleep(.1)
 for k,wt in [('z',.32),('z',.32),('z',.55)]:
  tap(k);time.sleep(wt)
# advance until next choices are visible
best=None;gc=0;t0=time.time();lastz=0
while time.time()-t0<14:
 o=obs();a=o['screen'];gc=green_count(a)
 if gc>200:
  best=a.copy();break
 if time.time()-lastz>.22:
  tap('z');lastz=time.time()
 time.sleep(.025)
keyset()
if best is None:
 print('capture failed green',gc,{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle','room_name']})
 drv.shot('runs/devin_swe1/quiz_capture_failed.png')
else:
 Image.fromarray(best).convert('RGB').resize((1280,960),Image.NEAREST).save(out)
 print('captured green',gc,{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','frame','in_battle']})
 susp.suspend(drv.env._pid)
 print('SUSPENDED')
