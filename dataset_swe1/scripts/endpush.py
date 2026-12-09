# room_water_undynebridgeend: short final spear bridge. Commit east; never stop.
import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,dead
from taschase import Sender,recover_gameover
from undertale_bench.ipc import _os_key,_focus_game

def run(send,maxt=45):
 t0=time.time();lastlog=0;lastz=0;hits=0
 while time.time()-t0<maxt:
  s=drv.st();room=s.get('room_name')
  if dead():log('ENDPUSH died',drv.pos());return False
  if room=='room_fastbattle' or rlib.in_spearseg(s):
   hits+=1;send.release();log('end fastbattle',hits,'hp',s.get('hp'));rlib.fastbattle_dodge_gap();continue
  if s.get('in_battle'):
   send.release();rlib.fleeif();continue
  if room is None:time.sleep(.01);continue
  if room!='room_water_undynebridgeend':
   log('ENDPUSH ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'))
   return True
  p=drv.pos()
  if p[0] is None:time.sleep(.01);continue
  x,y=p
  # forced cutscene/dialogue: tap z edges while otherwise preserving motion.
  if s.get('mv')==0 and time.time()-lastz>.5:
   send.release();time.sleep(.012);_focus_game();_os_key('z',True);time.sleep(.07);_os_key('z',False);lastz=time.time()
  # Tight rapid sawtooth inside the walkway. East never releases.
  keys={'right','down' if int(time.time()*8)%2==0 else 'up'}
  send.send(keys)
  if time.time()-lastlog>.35:
   log('endpush',p,'hp',s.get('hp'),'mv',s.get('mv'),'keys',send.held,'hits',hits)
   lastlog=time.time()
  time.sleep(.012)
 log('ENDPUSH timeout',drv.pos(),'hp',drv.st().get('hp'))
 return False

def main():
 drv.attach();send=Sender()
 try:
  for cyc in range(12):
   s=drv.st();room=s.get('room_name')
   log('end cycle',cyc,room,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
   if room=='room_gameover':send.release();recover_gameover();continue
   if room=='room_water_undynebridgeend':
    if run(send):return 0
    continue
   # If thrown backward into undynebridge, use the proven route follower rather than improvising.
   if room=='room_water_undynebridge':
    import routefollow
    if routefollow.follow_route(send):continue
    continue
   if room=='room_water_preundyne':
    import routefollow
    from taschase import prewalk
    if prewalk(send) and routefollow.follow_route(send):continue
    continue
   log('end unhandled',room,drv.pos());return 0
  return 1
 finally:send.release()
if __name__=='__main__':sys.exit(main())
