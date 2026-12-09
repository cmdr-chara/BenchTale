import sys,time,os
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
os.environ['PW']='20';os.environ['PH']='10'
import drv,rlib
from taschase import Sender,recover_gameover
from mazepath import solve,simplify
from rlib import log

TARGET=(575,230)

def plan_from(pos):
 best=None
 # exact position often lies between grid nodes; try nearby grid starts and prefer shortest useful route
 for dx in range(-8,9,2):
  for dy in range(-8,9,2):
   st=(pos[0]+dx,pos[1]+dy)
   p,_=solve('room_water16',st,TARGET)
   if p:
    sp=simplify(p)
    # score path length plus distortion from true pos
    score=sum(abs(b[0]-a[0])+abs(b[1]-a[1]) for a,b in zip(p,p[1:]))+abs(dx)*2+abs(dy)*2
    if best is None or score<best[0]:best=(score,sp,st)
 return best[1] if best else None

def follow_segment(send,tx,ty,maxt=8):
 t0=time.time();lp=None;lastprog=time.time()
 while time.time()-t0<maxt:
  s=drv.st()
  if s.get('in_battle') or s.get('room_name')!='room_water16':
   send.release();return 'interrupt'
  p=drv.pos()
  if p[0] is None:time.sleep(.02);continue
  x,y=p
  if abs(x-tx)<=2 and abs(y-ty)<=2:
   send.release();return 'ok'
  keys=set()
  ex=abs(x-tx);ey=abs(y-ty)
  # Align the small cross-corridor error before traveling down the corridor.
  # In water16 a 2px low drift is enough for the feet to clip the next wall lip.
  if ex>1 and ey>1:
   if ex<ey:keys.add('right' if tx>x else 'left')
   else:keys.add('down' if ty>y else 'up')
  elif ex>1:keys.add('right' if tx>x else 'left')
  elif ey>1:keys.add('down' if ty>y else 'up')
  else:
   send.release();return 'ok'
  send.send(keys)
  if lp is None or abs(x-lp[0])+abs(y-lp[1])>=2:lp=(x,y);lastprog=time.time()
  elif time.time()-lastprog>1.35:
   send.release();return 'stuck'
  time.sleep(.014)
 send.release();return 'timeout'

def main():
 drv.attach();send=Sender();drv.env.ipc.send_keys({k:False for k in ("left","right","up","down","z","x","c","enter","shift","ctrl","f4")})
 try:
  for cyc in range(100):
   s=drv.st();rm=s.get('room_name')
   if rm=='room_gameover':send.release();recover_gameover();continue
   if rm!='room_water16':
    log('LEFT16',rm,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
    drv.shot('runs/devin_swe1/after16.png')
    return 0
   if s.get('in_battle'):
    send.release();log('battle hp',s.get('hp'));rlib.flee2();log('battle done hp',drv.st().get('hp'));continue
   p=drv.pos()
   if p[0] is None:time.sleep(.03);continue
   # close enough to exit lane: commit east through the door
   if p[0]>=560 and 210<=p[1]<=245:
    log('exit commit',p);send.send({'right'});time.sleep(1.0);send.release();continue
   path=plan_from(p)
   if not path:
    log('NOPLAN',p);time.sleep(.4);continue
   # Drop points behind/already reached; first point can be a nearby snapped grid node.
   while path and abs(p[0]-path[0][0])<=4 and abs(p[1]-path[0][1])<=4:path.pop(0)
   if not path:continue
   # follow only the next corner, then replan. This prevents maze drift compounding.
   nxt=path[0]
   log('cy',cyc,'pos',p,'next',nxt,'hp',s.get('hp'))
   r=follow_segment(send,nxt[0],nxt[1])
   log(' seg',r,'now',drv.pos())
   if r=='stuck':
    # tiny axis-preserving backoff, then replan from truth
    x,y=drv.pos()
    back={'left'} if nxt[0]>x else {'right'} if nxt[0]<x else {'up'} if nxt[1]>y else {'down'}
    send.send(back);time.sleep(.12);send.release();time.sleep(.05)
   time.sleep(.015)
  log('solve16 cycle exhausted',drv.pos())
  return 1
 finally:send.release()
if __name__=='__main__':sys.exit(main())
