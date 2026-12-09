# General exact-collision room navigator for the Waterfall tail.
import sys,time,os
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
os.environ['PW']='20';os.environ['PH']='10'
import drv,rlib
from taschase import Sender,recover_gameover
from mazepath import solve,simplify
from rlib import log
KEYS=("left","right","up","down","z","x","c","enter","shift","ctrl","f4")

def release():
 try:drv.env.ipc.send_keys({k:False for k in KEYS})
 except Exception:pass

def plan(room,pos,target):
 best=None
 for dx in range(-8,9,2):
  for dy in range(-8,9,2):
   p,_=solve(room,(pos[0]+dx,pos[1]+dy),target)
   if p:
    score=sum(abs(b[0]-a[0])+abs(b[1]-a[1]) for a,b in zip(p,p[1:]))+abs(dx)*2+abs(dy)*2
    if best is None or score<best[0]:best=(score,simplify(p))
 return best[1] if best else None

def follow_segment(send,room,tx,ty,maxt=8):
 t0=time.time();lp=None;lastprog=time.time()
 while time.time()-t0<maxt:
  s=drv.st()
  if s.get('in_battle') or s.get('room_name')!=room:
   send.release();return 'interrupt'
  p=drv.pos()
  if p[0] is None:time.sleep(.02);continue
  x,y=p
  if abs(x-tx)<=2 and abs(y-ty)<=2:
   send.release();return 'ok'
  ex=abs(x-tx);ey=abs(y-ty);keys=set()
  # Travel the long axis while continuously correcting even a 1px cross-axis
  # drift. In these 20px maze slots, one pixel decides whether the foot mask
  # touches the next lip; pure axis-separated travel repeatedly wedged.
  if ex>=ey and ex>1:
   keys.add('right' if tx>x else 'left')
   if ey>=1:keys.add('down' if ty>y else 'up')
  elif ey>1:
   keys.add('down' if ty>y else 'up')
   if ex>=1:keys.add('right' if tx>x else 'left')
  elif ex or ey:
   if ex:keys.add('right' if tx>x else 'left')
   if ey:keys.add('down' if ty>y else 'up')
  else:send.release();return 'ok'
  send.send(keys)
  if lp is None or abs(x-lp[0])+abs(y-lp[1])>=2:lp=(x,y);lastprog=time.time()
  elif time.time()-lastprog>1.3:
   send.release();return 'stuck'
  time.sleep(.014)
 send.release();return 'timeout'

def navigate(room,target,commit_box,commit_keys={'right'},maxcyc=180):
 send=Sender()
 try:
  for cyc in range(maxcyc):
   s=drv.st();rm=s.get('room_name')
   if rm=='room_gameover':send.release();recover_gameover();continue
   if s.get('in_battle'):
    send.release();log('battle hp',s.get('hp'),'room',rm);rlib.flee2();log('battle done hp',drv.st().get('hp'));continue
   if rm!=room:
    log('ROOMDONE',room,'->',rm,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
    return True
   p=drv.pos()
   if p[0] is None:time.sleep(.025);continue
   x,y=p
   if commit_box[0]<=x<=commit_box[1] and commit_box[2]<=y<=commit_box[3]:
    log('commit',room,p);send.send(set(commit_keys));time.sleep(1.1);send.release();continue
   path=plan(room,p,target)
   if not path:
    log('NOPLAN',room,p);time.sleep(.3);continue
   while path and abs(x-path[0][0])<=4 and abs(y-path[0][1])<=4:path.pop(0)
   if not path:continue
   nxt=path[0]
   if cyc%4==0:log('nav',room,p,'->',nxt,'hp',s.get('hp'))
   r=follow_segment(send,room,nxt[0],nxt[1])
   if r in ('stuck','timeout'):
    log('seg',r,'pos',drv.pos(),'target',nxt)
    # reverse only a hair, then replan from truth
    x2,y2=drv.pos()
    if nxt[0]>x2:back={'left'}
    elif nxt[0]<x2:back={'right'}
    elif nxt[1]>y2:back={'up'}
    else:back={'down'}
    send.send(back);time.sleep(.09);send.release();time.sleep(.04)
   time.sleep(.012)
  log('nav exhausted',room,drv.pos())
  return False
 finally:send.release()

def main():
 drv.attach();release()
 s=drv.st();log('attach',s.get('room_name'),drv.pos(),'hp',s.get('hp'))
 if s.get('room_name')=='room_water17':
  ok=navigate('room_water17',(610,290),(555,610,270,305),{'right'})
  log('water17 result',ok,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
  drv.shot('runs/devin_swe1/after17.png')
  return 0 if ok else 1
 log('not water17',s.get('room_name'),drv.pos())
 return 0
if __name__=='__main__':sys.exit(main())
