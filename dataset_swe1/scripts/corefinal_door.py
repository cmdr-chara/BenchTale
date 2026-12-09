import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'runs/devin_swe1')
import drv,precise,corenav

def brief():
 s=drv.st();return {k:s.get(k) for k in ['room_name','hp','plot','kills','interact','dialogue','intr','mv','facing','objs']}|{'pos':drv.pos()}

def face_up():
 precise.rel();precise.focus();precise.setdir(0,-1);time.sleep(.08);precise.rel();time.sleep(.05)

def advance(seconds=8):
 t0=time.time();last=0
 while time.time()-t0<seconds:
  s=drv.st()
  if time.time()-last>.32 and (s.get('interact') or s.get('dialogue') or s.get('mv')==0):
   drv.tap('z',.03);last=time.time()
  time.sleep(.04)

drv.attach();precise.rel();precise.focus()
print('start',brief(),flush=True)
# Stand directly before the elevator doors and interact while facing up.
for tx,ty in [(1102,102),(1092,102),(1102,112),(1090,112)]:
 corenav.move_x(tx,timeout=4);corenav.move_y(ty,timeout=3)
 face_up()
 for j in range(3):
  drv.tap('z',.25)
  print('zprobe',tx,ty,j,brief(),flush=True)
  advance(2)
  if drv.st().get('plot')>=199 or drv.st().get('interact') or drv.st().get('dialogue'):
   break
 if drv.st().get('plot')>=199:break
# If the door interaction triggered Alphys's confession, advance it fully.
t0=time.time();last=0
while time.time()-t0<150:
 s=drv.st()
 if s.get('plot')>=199 and not s.get('interact') and not s.get('dialogue'):
  print('confession complete',brief(),flush=True);break
 if time.time()-last>.3:drv.tap('z',.03);last=time.time()
 time.sleep(.04)
# Door should now be open; probe left/north into it.
for tx,ty in [(1100,102),(1090,102),(1088,95),(1090,85),(1090,70)]:
 if drv.st().get('room_name')!='room_fire_core_final':break
 corenav.move_x(tx,timeout=3);corenav.move_y(ty,timeout=3)
 print('enterprobe',tx,ty,brief(),flush=True)
 time.sleep(.4)
print('final',brief(),flush=True)
precise.rel()
