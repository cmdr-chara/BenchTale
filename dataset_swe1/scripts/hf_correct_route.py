import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,qflee
from undertale_bench.ipc import _os_key,_focus_game

def key(k,d):_focus_game();_os_key(k,d)
def rel():
 for k in ('left','right','up','down'):key(k,False)
def hm(dx,dy):
 key('left',dx<0);key('right',dx>0);key('up',dy<0);key('down',dy>0)
def ztap():key('z',True);time.sleep(.07);key('z',False);time.sleep(.18)
def steer(room,tx,ty,tol=5,timeout=12):
 t0=time.time();last=None
 while time.time()-t0<timeout:
  s=drv.st();x,y=drv.pos()
  if s.get('room_name')!=room:rel();return 'roomchange'
  if s.get('in_battle'):rel();qflee.flee();continue
  if x is None:time.sleep(.06);continue
  if abs(x-tx)<=tol and abs(y-ty)<=tol:rel();return True
  if s.get('mv')==0 or s.get('dialogue') or s.get('interact'):
   rel();ztap()
  else:
   dx=tx-x;dy=ty-y
   if abs(dx)>tol and abs(dy)>tol:hm(1 if dx>0 else -1,1 if dy>0 else -1)
   elif abs(dx)>tol:hm(1 if dx>0 else -1,0)
   else:hm(0,1 if dy>0 else -1)
  time.sleep(.045)
 rel();return False

def push(room,dirx,diry,timeout=10):
 rel();hm(dirx,diry);t0=time.time();last=None
 while time.time()-t0<timeout:
  s=drv.st();x,y=drv.pos()
  tup=(s.get('room_name'),x,y,s.get('mv'),s.get('hp'),s.get('plot'),s.get('dialogue'),s.get('interact'))
  if tup!=last:print('state',tup,flush=True);last=tup
  if s.get('in_battle'):
   rel();qflee.flee();hm(dirx,diry)
  if s.get('room_name')!=room:rel();return True
  time.sleep(.06)
 rel();return False

drv.attach();print('start',drv.st().get('room_name'),drv.pos(),flush=True)
# back west out of R3 if needed
if drv.st().get('room_name')=='room_fire_elevator_r3':
 print('back west',push('room_fire_elevator_r3',-1,0),flush=True)
print('in',drv.st().get('room_name'),drv.pos(),flush=True)
# navigate hotelfront1 to north door x240 lane, then up
if drv.st().get('room_name')=='room_fire_hotelfront_1':
 print('to240,140',steer('room_fire_hotelfront_1',240,140,tol=6,timeout=14),flush=True)
 print('upout',push('room_fire_hotelfront_1',0,-1,timeout=10),flush=True)
print('end',drv.st().get('room_name'),drv.pos(),drv.st().get('hp'),drv.st().get('plot'),drv.st().get('kills'),'objs',drv.st().get('objs'),flush=True)
