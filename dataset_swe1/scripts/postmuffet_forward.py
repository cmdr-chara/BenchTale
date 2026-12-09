import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,qflee
from undertale_bench.ipc import _os_key,_focus_game
drv.attach()
def key(k,d):_focus_game();_os_key(k,d)
def rel():
 for k in ('left','right','up','down'):key(k,False)
def z():key('z',True);time.sleep(.12);key('z',False);time.sleep(.12)
rel();key('right',True);last=None;t0=time.time();lz=0
while time.time()-t0<240:
 s=drv.st();r=s.get('room_name');x,y=drv.pos();now=time.time()
 if s.get('in_battle'):
  rel();print('random battle flee',s.get('battlegroup'),flush=True);qflee.flee();rel();key('right',True)
 tup=(r,x,y,s.get('mv'),s.get('interact'),s.get('dialogue'))
 if tup!=last:print('fwd',tup,'hp',s.get('hp'),'plot',s.get('plot'),flush=True);last=tup
 if s.get('mv')==0 or s.get('interact') or s.get('dialogue'):
  key('right',False)
  if now-lz>.5:z();lz=now
 else:key('right',True)
 if r in ('room_fire_hotellobby','room_fire_precore','room_fire_core1'):
  print('MILESTONE',r,drv.pos(),s.get('hp'),s.get('plot'),s.get('kills'),flush=True);break
 time.sleep(.06)
rel();print('end',drv.st().get('room_name'),drv.pos(),drv.st().get('hp'),drv.st().get('plot'),drv.st().get('kills'),flush=True)
