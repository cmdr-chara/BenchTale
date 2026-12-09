import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv,precise,storymove as sm

def tap(k,wait=.18):
 precise.focus();precise.key(k,True);time.sleep(.055);precise.key(k,False);time.sleep(wait)
def flags():
 f=(sm.st().get('flags_csv') or '').split(',')
 return tuple((f[i] if len(f)>i else '?') for i in [450,452,453,454])
def pump_story():
 s=sm.st();alt=0
 while s.get('room_name')=='room_storybattle':
  tap('x',.16);tap('z',.28);alt+=1
  if alt%20==0:print('storypump',alt,sm.brief(),flags(),flush=True)
  s=sm.st()
 precise.rel();time.sleep(.4)
sm.drv.attach();sm.precise.rel();print('start',sm.brief(),flags(),flush=True)
basement=('room_basement1_final','room_basement2_final','room_basement3_final','room_basement4_final','room_lastruins_corridor')
tend=time.time()+600;lastroom=None;lastlog=0
while time.time()<tend:
 s=sm.st();room=s.get('room_name')
 if room=='room_storybattle':
  print('story_enter',sm.brief(),flags(),flush=True);pump_story();print('story_exit',sm.brief(),flags(),flush=True);continue
 if room not in basement:
  print('stoproom',sm.brief(),flags(),flush=True);break
 if room!=lastroom:
  print('room',room,sm.brief(),flags(),flush=True);lastroom=room
 # hold east; release instantly if story/transition steals control
 precise.focus();precise.setdir(1,0);time.sleep(.06)
 if time.time()-lastlog>20:
  print('walk',sm.brief(),flags(),flush=True);lastlog=time.time()
precise.rel();print('final',sm.brief(),flags(),sm.st().get('objs'),flush=True)
