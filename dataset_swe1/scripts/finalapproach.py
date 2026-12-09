import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from taschase import Sender,recover_gameover
from undertale_bench.ipc import _os_key,_focus_game
from rlib import log

def zedge():
 _focus_game();_os_key('z',True);time.sleep(.075);_os_key('z',False);time.sleep(.16)

def roomwalk(room,way,commit,timeout=80):
 send=Sender();wi=0;t0=time.time();lastz=0;lastplot=drv.st().get('plot')
 try:
  while time.time()-t0<timeout:
   s=drv.st();rm=s.get('room_name');p=drv.pos()
   if rm=='room_gameover':send.release();recover_gameover();continue
   if s.get('in_battle'):
    send.release();log('unexpected battle',rm,'hp',s.get('hp'));rlib.flee2();continue
   if rm!=room:log('ROOMEXIT',room,'->',rm,p,'plot',s.get('plot'));return True
   if s.get('plot')!=lastplot:log('PLOT',lastplot,'->',s.get('plot'),'at',p);lastplot=s.get('plot')
   if p[0] is None:time.sleep(.025);continue
   x,y=p
   if wi>=len(way):keys=set(commit)
   else:
    tx,ty=way[wi]
    if abs(x-tx)<=3 and abs(y-ty)<=3:log('wp',way[wi],p);wi+=1;continue
    keys=set()
    if abs(x-tx)>1:keys.add('right' if tx>x else 'left')
    if abs(y-ty)>1:keys.add('down' if ty>y else 'up')
   # advance text edges, but do not treat ordinary interact=1 cutscene locks as requiring constant input
   if s.get('dialogue') and time.time()-lastz>.46:
    send.release();zedge();lastz=time.time();continue
   send.send(keys);time.sleep(.016)
  log('walk timeout',room,drv.pos(),'plot',drv.st().get('plot'))
  return False
 finally:send.release()

def main():
 drv.attach();drv.env.ipc.send_keys({k:False for k in ('left','right','up','down','z','x','c','enter','shift','ctrl','f4')})
 for cyc in range(20):
  s=drv.st();rm=s.get('room_name')
  log('approach cycle',cyc,rm,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'inter',s.get('interact'))
  if rm=='room_water19':
   if roomwalk(rm,[(290,135),(315,135)],{'right'},30):continue
   return 1
  if rm=='room_water20':
   if roomwalk(rm,[(100,105),(380,105),(570,105),(605,105)],{'right'},70):continue
   return 1
  if rm=='room_water21':
   if roomwalk(rm,[(80,125),(180,125),(270,125),(315,130)],{'right'},50):continue
   return 1
  log('unhandled/complete',rm,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'inter',s.get('interact'))
  drv.shot('runs/devin_swe1/approachnow.png')
  return 0
 return 1
if __name__=='__main__':sys.exit(main())
