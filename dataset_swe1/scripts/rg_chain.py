import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav,rlib
from undertale_bench.ipc import _os_key

def log(*a):print(*a,flush=True)
def hold(k,sec):
 _os_key(k,True);time.sleep(sec);_os_key(k,False);time.sleep(.1)
def release():
 for k in ['left','right','up','down']:_os_key(k,False)
def clear_dialog(maxn=80):
 n=0
 while n<maxn:
  s=drv.st()
  if not (s.get('dialogue') or s.get('choicer')):return
  hotnav.tapz(.42);n+=1

def march_west(timeout=90):
 hotnav.attach();release();t0=time.time();lastroom=drv.st().get('room');lastz=0;lastp=None;stall=0
 _os_key('left',True)
 try:
  while time.time()-t0<timeout:
   s=drv.st()
   if s.get('room_name')=='room_gameover':
    log('gameover');return False
   if s.get('in_battle') or s.get('room_name')=='room_battle':
    log('BATTLE bg',s.get('battlegroup'),'hp',s.get('hp'));return True
   if s.get('dialogue') or s.get('choicer'):
    hotnav.tapz(.36);continue
   if s.get('room')!=lastroom:
    log('room',lastroom,'->',s.get('room'),s.get('room_name'),drv.pos());lastroom=s.get('room');lastp=None;stall=0
   p=drv.pos()
   if p[0] is not None:
    if p==lastp:stall+=1
    else:stall=0
    lastp=p
    if stall>35:
     log('stall jog',p,'room',s.get('room'),'interact',s.get('interact'),'mv',s.get('mv'))
     # momentarily release left, correct to lane center then resume
     _os_key('left',False)
     lane=144 if s.get('room')==164 else 320
     if p[1]<lane:hold('down',.12)
     elif p[1]>lane:hold('up',.12)
     else:hold('down',.08);hold('up',.08)
     _os_key('left',True);stall=0
   time.sleep(.055)
 finally:
  release()
 log('march timeout',drv.pos(),drv.st().get('room'))
 return False

def main():
 hotnav.attach()
 s=drv.st();log('chain start',s.get('room'),s.get('room_name'),drv.pos(),s.get('hp'),s.get('plot'))
 # move off save star vertically before westbound march
 if s.get('room')==164:
  p=drv.pos()
  if p[1] and p[1]<140:hold('down',.35)
 ok=march_west()
 log('chain end',ok,drv.pos(),{k:drv.st().get(k) for k in ['room','room_name','hp','plot','soul_x','soul_y','in_battle','battlegroup','dialogue','interact','mv']})
 hotnav.shot('runs/devin_swe1/rg_chain_end.png')
 return 0 if ok else 2
if __name__=='__main__':sys.exit(main())
