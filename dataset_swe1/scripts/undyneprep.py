import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from taschase import Sender
from undertale_bench.ipc import _os_key,_focus_game
from rlib import log

def zedge():
 _focus_game();_os_key('z',True);time.sleep(.075);_os_key('z',False);time.sleep(.14)

def moveto(points,timeout=30):
 send=Sender();wi=0;t0=time.time()
 try:
  while time.time()-t0<timeout and wi<len(points):
   s=drv.st();p=drv.pos()
   if s.get('interact') or not s.get('mv'):send.release();return True
   if p[0] is None:time.sleep(.02);continue
   x,y=p;tx,ty=points[wi]
   if abs(x-tx)<=3 and abs(y-ty)<=3:log('wp',points[wi],p);wi+=1;continue
   keys=set()
   if abs(x-tx)>1:keys.add('right' if tx>x else 'left')
   if abs(y-ty)>1:keys.add('down' if ty>y else 'up')
   send.send(keys);time.sleep(.016)
 finally:send.release()
 return wi>=len(points)

def main():
 drv.attach();drv.env.ipc.send_keys({k:False for k in ('left','right','up','down','z','x','c','enter','shift','ctrl','f4')})
 log('start',drv.pos(),'plot',drv.st().get('plot'))
 moveto([(100,645),(145,645),(145,605),(145,590)],35)
 log('pre-scene state',drv.pos(),{k:drv.st().get(k) for k in ['plot','interact','dialogue','mv']})
 # Advance the entire Undyne monologue. No choices occur here.
 t0=time.time();lastz=0;lastshot=0;lastplot=drv.st().get('plot')
 while time.time()-t0<240:
  s=drv.st()
  if s.get('plot')!=lastplot:log('PLOT',lastplot,'->',s.get('plot'),'t',round(time.time()-t0,1));lastplot=s.get('plot')
  if s.get('plot')>=121 and not s.get('interact') and not s.get('dialogue'):
   log('MONOLOGUE DONE',drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'))
   break
  if s.get('dialogue') and time.time()-lastz>.42:
   zedge();lastz=time.time()
  if time.time()-lastshot>10:
   try:drv.shot('runs/devin_swe1/undynemono_%d.png'%int(time.time()-t0))
   except Exception:pass
   lastshot=time.time()
  time.sleep(.1)
 print('final',drv.pos(),{k:drv.st().get(k) for k in ['room_name','plot','hp','interact','dialogue','mv']})
 drv.shot('runs/devin_swe1/aftermono.png')
 return 0 if drv.st().get('plot')>=121 else 1
if __name__=='__main__':sys.exit(main())
