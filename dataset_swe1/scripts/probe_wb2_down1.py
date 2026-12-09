import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,qflee
from rlib import dead
KEYS=('left','right','up','down','z','x','c','enter','shift','ctrl','f4')
def send(keys):drv.env.ipc.send_keys({k:(k in keys) for k in KEYS})
drv.attach();print('start',drv.pos(),flush=True)
t0=time.time();logt=0;rode=False
while time.time()-t0<15:
 s=drv.st()
 if dead():send(set());print('DEAD');sys.exit(1)
 if s.get('in_battle'):send(set());print('battle',s.get('battlegroup'));qflee.flee();continue
 if s.get('dialogue') or s.get('choicer'):send(set());drv.tap('z',.2);continue
 p=drv.pos()
 if time.time()-logt>.2:print('pos',p,'in',s.get('interact'),'mv',s.get('mv'),flush=True);logt=time.time()
 if s.get('interact') or not s.get('mv'):
  send(set());rode=True;print('TRIGGER',p,flush=True)
  time.sleep(.1);continue
 if rode:
  print('LANDED',p,flush=True);drv.shot('runs/devin_swe1/wb2_after_down1.png');sys.exit(0)
 x,y=p
 keys=set()
 # stay centered in the vertical shaft and move down onto D vent at x280,y260
 if x<279:keys.add('right')
 elif x>281:keys.add('left')
 if y<268:keys.add('down')
 if not keys:keys={'down'}
 send(keys);time.sleep(.025)
send(set());print('TIMEOUT',drv.pos(),flush=True);sys.exit(3)
