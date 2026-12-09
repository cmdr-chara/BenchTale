# Navigate trashzone2 upward using exact object-layout-informed waypoints.
import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from taschase import Sender,recover_gameover
from undertale_bench.ipc import _os_key,_focus_game
from rlib import log,dead

WAY=[(150,790),(160,735),(160,675),(238,675),(175,640),(175,565),(175,455),(198,455),(190,360),(175,330),(175,260),(180,180),(180,35),(180,-5)]

def zedge(send):
 send.release();time.sleep(.025);_focus_game();_os_key('z',True);time.sleep(.08);_os_key('z',False);time.sleep(.16)

def navigate(send,maxt=90):
 wi=0
 # If already partway up the room, skip waypoints that are south of us.
 pp=drv.pos()
 if pp[1] is not None:
  while wi+1<len(WAY) and WAY[wi][1]>pp[1]+5: wi+=1
 t0=time.time();lastlog=0;lastz=0;lastprog=time.time();lp=None
 while time.time()-t0<maxt:
  s=drv.st();room=s.get('room_name');p=drv.pos()
  if dead():log('tz2 dead');return False
  if room=='room_fastbattle' or rlib.in_spearseg(s):send.release();rlib.fastbattle_dodge_gap();continue
  if s.get('in_battle'):
   send.release();log('tz2 battle; using generic pacifist handler',p,'hp',s.get('hp'))
   # normal battle handling is deliberately left to outer agent for now
   return True
  if room!='room_water_trashzone2':
   log('TZ2 ROOM CHANGED ->',room,p,'hp',s.get('hp'),'plot',s.get('plot'))
   return True
  if p[0] is None:time.sleep(.02);continue
  x,y=p
  if s.get('mv')==0 or s.get('interact'):
   if time.time()-lastz>.42:zedge(send);lastz=time.time()
   time.sleep(.025);continue
  tx,ty=WAY[wi]
  dx=tx-x;dy=ty-y
  if abs(dx)<=4 and abs(dy)<=4:
   log('waypoint',wi,WAY[wi],'reached at',p)
   wi+=1
   if wi>=len(WAY):send.send({'up'});time.sleep(.2);continue
   continue
  keys=set()
  # Axis-separated movement: Undertale collision often cancels both components
  # when a diagonal brushes a trash solid, so finish x before moving y.
  if dx>3:keys.add('right')
  elif dx<-3:keys.add('left')
  elif dy>3:keys.add('down')
  elif dy<-3:keys.add('up')
  if not keys:keys={'up'}
  send.send(keys)
  if lp is None or abs(x-lp[0])+abs(y-lp[1])>3:lp=(x,y);lastprog=time.time()
  elif time.time()-lastprog>2.2:
   # unstick by sidestepping perpendicular for a moment, then reacquire
   log('tz2 stuck sidestep',p,'target',WAY[wi],keys)
   alt={'up','left'} if 'right' in keys else {'up','right'} if 'down' in keys else {'down','right'}
   send.send(alt);time.sleep(.28);lastprog=time.time();lp=None
  if time.time()-lastlog>.35:
   log('tz2',p,'wp',wi,WAY[min(wi,len(WAY)-1)],'hp',s.get('hp'),'keys',send.held,'mv',s.get('mv'))
   lastlog=time.time()
  time.sleep(.014)
 log('TZ2 timeout',drv.pos(),'hp',drv.st().get('hp'))
 return False

def main():
 drv.attach();send=Sender()
 try:
  for cyc in range(8):
   s=drv.st();room=s.get('room_name')
   log('tz2 cycle',cyc,room,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
   if room=='room_gameover':recover_gameover();continue
   if room=='room_water_trashzone2':
    if navigate(send):return 0
    continue
   log('tz2 unhandled/complete',room,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
   return 0
  return 1
 finally:send.release()
if __name__=='__main__':sys.exit(main())
