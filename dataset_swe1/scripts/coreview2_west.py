import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,qflee
from rlib import diag,dead

drv.attach();cur=drv.st().get('room_name')
print('start',cur,drv.pos(),flush=True)
t0=time.time();stable=0;logt=0;last=None;still=0
while time.time()-t0<60:
 s=drv.st();room=s.get('room_name')
 if dead():print('DEAD',flush=True);sys.exit(1)
 if room!=cur:
  stable+=1;time.sleep(.15)
  if stable>=3:
   print('ROOMEXIT_CONFIRMED',cur,'->',room,'pos',drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'objs',s.get('objs'),flush=True);sys.exit(0)
  continue
 stable=0
 if s.get('in_battle'):
  print('battle',s.get('battlegroup'),flush=True);qflee.flee();continue
 if s.get('dialogue') or s.get('choicer') or s.get('mv')==0:
  msg=(s.get('msg') or '')[-180:]
  print('text/lock',s.get('dialogue'),s.get('choicer'),s.get('mv'),msg,flush=True)
  drv.tap('z',.25);time.sleep(.35);continue
 p=drv.pos()
 if p[0] is None:time.sleep(.1);continue
 x,y=p
 if time.time()-logt>2:print('pos',x,y,flush=True);logt=time.time()
 keys=['left']
 if y<145:keys.append('down')
 elif y>175:keys.append('up')
 diag(keys,.25)
 if drv.pos()==p:
  still+=1
  if still>4:
   print('stuck',p,'diag probe',flush=True);diag(['left','up' if y>155 else 'down'],.28);still=0
 else:still=0
print('TIMEOUT',drv.st().get('room_name'),drv.pos(),flush=True);sys.exit(3)
