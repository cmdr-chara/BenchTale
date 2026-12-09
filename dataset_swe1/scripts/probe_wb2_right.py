import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,qflee
from rlib import diag,dead
drv.attach();cur=drv.st().get('room_name')
print('start',cur,drv.pos(),flush=True)
t0=time.time();logt=0;rode=False;landed=None
while time.time()-t0<30:
 s=drv.st()
 if dead():print('DEAD',flush=True);sys.exit(1)
 if s.get('room_name')!=cur:
  print('ROOMEXIT',cur,'->',s.get('room_name'),drv.pos(),flush=True);sys.exit(0)
 if s.get('in_battle'):
  print('battle',s.get('battlegroup'),flush=True);qflee.flee();continue
 if s.get('dialogue') or s.get('choicer'):
  print('TEXT',flush=True);drv.tap('z',.2);continue
 p=drv.pos()
 if time.time()-logt>.25:
  print('pos',p,'interact',s.get('interact'),'mv',s.get('mv'),'rode',rode,flush=True);logt=time.time()
 if s.get('interact')==1 or s.get('mv')==0:
  rode=True
  drv.env.ipc.send_keys({k:False for k in ('left','right','up','down','z','x','c','enter','shift','ctrl','f4')})
  time.sleep(.06);continue
 if rode:
  print('LANDED',p,'interact',s.get('interact'),'mv',s.get('mv'),flush=True)
  drv.shot('runs/devin_swe1/wb2_after_right.png')
  sys.exit(0)
 if p[0] is None:time.sleep(.06);continue
 x,y=p
 keys=[]
 # We are in cell x180-260/y200-280. The right vent is x220-240/y240-260.
 # Enter it horizontally from the left; no other vent exists in this cell.
 if x<219:keys.append('right')
 if y<244:keys.append('down')
 elif y>256:keys.append('up')
 if not keys:keys=['right']
 diag(keys,.12)
print('TIMEOUT',drv.pos(),flush=True);sys.exit(3)
