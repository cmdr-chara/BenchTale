import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv,precise,storymove as sm

def flags():
 f=(sm.st().get('flags_csv') or '').split(',')
 return tuple((f[i] if len(f)>i else '?') for i in [450,452,453,454])
def hold_east_until_change(room,secs=180):
 precise.focus();precise.setdir(1,0);t0=time.time();last=time.time()
 while time.time()-t0<secs:
  s=sm.st()
  if s.get('room_name')!=room:
   precise.rel();return True
  if sm.busy(s):
   precise.rel();sm.ztap() if hasattr(sm,'ztap') else None
   precise.focus();precise.key('z',True);time.sleep(.06);precise.key('z',False);time.sleep(.35)
   if sm.st().get('room_name')==room:precise.setdir(1,0)
  else:
   precise.setdir(1,0);time.sleep(.05)
 precise.rel();return False
sm.drv.attach();sm.precise.rel();print('start',sm.brief(),flags(),flush=True)
tend=time.time()+600
seen=[]
while time.time()<tend:
 s=sm.st();room=s.get('room_name')
 if room not in ('room_basement1_final','room_basement2_final','room_basement3_final','room_basement4_final','room_lastruins_corridor'):
  print('stoproom',sm.brief(),flags(),flush=True);break
 if room not in seen:seen.append(room);print('room',room,sm.brief(),flags(),flush=True)
 ok=hold_east_until_change(room)
 print('edge',room,'ok',ok,sm.brief(),flags(),flush=True)
 if not ok:break
 time.sleep(1)
print('final',sm.brief(),flags(),sm.st().get('objs'),flush=True)
