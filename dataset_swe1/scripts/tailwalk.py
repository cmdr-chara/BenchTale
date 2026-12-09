import sys,time,os,json
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from taschase import Sender,recover_gameover
from undertale_bench.ipc import _os_key,_focus_game
from rlib import log,dead

KEYS=('left','right','up','down','z','x','c','enter','shift','ctrl','f4')

def zedge():
 _focus_game();_os_key('z',True);time.sleep(.08);_os_key('z',False);time.sleep(.18)

def walk(points,room=None,maxt=35,pushlast=None):
 """Axis-separated continuous walk through waypoints. Handles battle interruptions."""
 send=Sender()
 try:
  wi=0;t0=time.time();lp=None;lastprog=time.time();lastz=0
  while time.time()-t0<maxt:
   s=drv.st();rm=s.get('room_name');p=drv.pos()
   if dead():send.release();return False,'dead'
   if s.get('in_battle'):
    send.release();log('encounter at',p,'hp',s.get('hp'),'room',rm);rlib.flee2();log('encounter resolved hp',drv.st().get('hp'));continue
   if room and rm!=room:
    send.release();return True,'room:'+str(rm)
   if p[0] is None:time.sleep(.025);continue
   x,y=p
   if wi>=len(points):
    keys=set(pushlast or [])
   else:
    tx,ty=points[wi]
    if abs(x-tx)<=4 and abs(y-ty)<=4:
     log('wp',wi,(tx,ty),'at',p);wi+=1;continue
    keys=set()
    # finish horizontal first unless horizontal already aligned; this avoids diagonal wall cancellation
    if abs(x-tx)>4:keys.add('right' if tx>x else 'left')
    elif abs(y-ty)>4:keys.add('down' if ty>y else 'up')
   if (s.get('dialogue') or s.get('choicer') or s.get('interact')) and time.time()-lastz>.65:
    send.release();zedge();lastz=time.time();continue
   send.send(keys)
   if lp is None or abs(x-lp[0])+abs(y-lp[1])>3:lp=(x,y);lastprog=time.time()
   elif time.time()-lastprog>2.0:
    # perpendicular jiggle, then resume
    log('stuck',p,'wi',wi,'keys',keys)
    alt={'down'} if 'right' in keys or 'left' in keys else {'right'}
    send.send(alt);time.sleep(.22);lastprog=time.time();lp=None
   time.sleep(.018)
  send.release();return False,'timeout'
 finally:send.release()

def main():
 drv.attach()
 log('attach',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
 # room_water_shop: straight east lane y130-145, avoiding southern shop exit.
 while True:
  rm=drv.st().get('room_name')
  if rm=='room_gameover':recover_gameover();continue
  if rm=='room_water_shop':
   ok,why=walk([(40,130),(290,135),(320,135)],room=rm,maxt=30,pushlast={'right'})
   log('shop walk',ok,why,drv.st().get('room_name'),drv.pos())
   if ok:continue
   return 1
  if rm=='room_water15':
   ok,why=walk([(60,130),(300,130),(600,130),(900,130),(1005,130)],room=rm,maxt=70,pushlast={'right'})
   log('water15 walk',ok,why,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
   if ok:continue
   return 1
  log('unhandled/complete',rm,drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
  drv.shot('runs/devin_swe1/tailnow.png')
  return 0
if __name__=='__main__':sys.exit(main())
