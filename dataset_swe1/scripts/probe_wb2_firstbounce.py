import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,qflee
from rlib import diag,dead

drv.attach();cur=drv.st().get('room_name')
print('start',cur,drv.pos(),flush=True)
t0=time.time();logt=0;phase='approach';stable=0
while time.time()-t0<70:
 s=drv.st()
 if dead():print('DEAD',flush=True);sys.exit(1)
 if s.get('room_name')!=cur:
  stable+=1;time.sleep(.15)
  if stable>=3:
   print('ROOMEXIT_CONFIRMED',cur,'->',s.get('room_name'),'pos',drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'objs',s.get('objs'),flush=True);sys.exit(0)
  continue
 stable=0
 if s.get('in_battle'):
  print('battle',s.get('battlegroup'),flush=True);qflee.flee();continue
 if s.get('dialogue') or s.get('choicer'):
  print('TEXT',s.get('dialogue'),s.get('choicer'),(s.get('msg') or '')[-180:],flush=True)
  drv.tap('z',.25);time.sleep(.35);continue
 p=drv.pos()
 if time.time()-logt>.35:
  print('pos',p,'interact',s.get('interact'),'mv',s.get('mv'),'phase',phase,flush=True);logt=time.time()
 if s.get('interact')==1 or s.get('mv')==0:
  # bounce/cutscene owns movement; just observe
  time.sleep(.08);continue
 if p[0] is None:time.sleep(.1);continue
 x,y=p
 # approach the first right arrow at x140,y320; use y315-325 then east contact
 keys=[]
 if x<136:keys.append('right')
 if y<315:keys.append('down')
 elif y>327:keys.append('up')
 if not keys:keys=['right']
 diag(keys,.18)
print('TIMEOUT',drv.st().get('room_name'),drv.pos(),'interact',drv.st().get('interact'),'mv',drv.st().get('mv'),flush=True);sys.exit(3)
