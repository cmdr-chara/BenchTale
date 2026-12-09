import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,navsimple,qflee
from navsimple import key,rel,tapz,holdmap
drv.attach();print('start',drv.st().get('room_name'),drv.pos(),flush=True)
# align to east exit lane then push right
navsimple.goto(430,140,tol=7,timeout=10,logtag='hf1')
rel();key('right',True);t0=time.time();last=None
while time.time()-t0<15:
 s=drv.st();x,y=drv.pos()
 tup=(s.get('room_name'),x,y,s.get('mv'),s.get('hp'),s.get('plot'),s.get('dialogue'),s.get('interact'))
 if tup!=last:print('state',tup,flush=True);last=tup
 if s.get('in_battle'):
  rel();qflee.flee();key('right',True)
 if s.get('room_name')!='room_fire_hotelfront_1':print('ROOMCHANGE',flush=True);break
 time.sleep(.06)
rel();print('end',drv.st().get('room_name'),drv.pos(),drv.st().get('hp'),drv.st().get('plot'),drv.st().get('kills'),'objs',drv.st().get('objs'),flush=True)
