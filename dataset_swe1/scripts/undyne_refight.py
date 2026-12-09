import sys,time,math
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from taschase import KEYS
from undertale_bench.ipc import _os_key,_focus_game
from rlib import log
drv.attach();env=drv.env

def tap(k,hold=.16,w=.24):_focus_game();_os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(w)
def block_dir(direction):
 d=direction%360
 if d<45 or d>=315:return 'left'
 if 45<=d<135:return 'down'
 if 135<=d<225:return 'right'
 return 'up'
cur=None;lastz=0;menu_stage='main';lastmove=0;healed=False;out_since=None;t0=time.time();lastlog=0;lasthp=None
env.ipc.send_keys({k:False for k in KEYS})
while time.time()-t0<240:
 s=drv.st();rm=s.get('room_name')
 if rm=='room_gameover':env.ipc.send_keys({k:False for k in KEYS});log('dead');break
 if rm!='room_battle' or not s.get('in_battle'):
  if out_since is None:out_since=time.time()
  if time.time()-out_since>.8:env.ipc.send_keys({k:False for k in KEYS});log('really out',rm,drv.pos(),'hp',s.get('hp'));break
 else:out_since=None
 bl=s.get('blt') or [];sx=s.get('soul_x');sy=s.get('soul_y');hp=s.get('hp')
 if hp!=lasthp and hp is not None:log('hp',hp);lasthp=hp
 if bl:
  cx=(sx if sx is not None else 312)+8;cy=(sy if sy is not None else 234)+8
  best=None
  for b in bl:
   if not isinstance(b,(list,tuple)) or len(b)<4:continue
   bx,by,sp10,direction=b[:4];dist=math.hypot(cx-bx,cy-by);eta=dist/max(.5,sp10/10)
   if best is None or eta<best[0]:best=(eta,dist,bx,by,sp10,direction)
  if best:
   want=block_dir(best[5])
   if want!=cur:env.ipc.send_keys({k:(k==want) for k in ('left','right','up','down')});cur=want
  time.sleep(.005);continue
 if cur:env.ipc.send_keys({k:False for k in ('left','right','up','down')});cur=None
 # main command row
 if sy is not None and sy>400:
  x=sx
  if not healed:
   target=353
   if x is not None and abs(x-target)>20 and time.time()-lastmove>.25:
    tap('right' if x<target else 'left',hold=.15,w=.06);lastmove=time.time()
   elif x is not None and abs(x-target)<=20:
    tap('z',hold=.15,w=.3);menu_stage='item';log('open item')
   if menu_stage=='item':
    tap('down',hold=.15,w=.08);tap('z',hold=.15,w=.4);log('ate bun');healed=True;menu_stage='main'
  else:
   target=508
   if menu_stage=='main':
    if x is not None and abs(x-target)>20 and time.time()-lastmove>.25:
     tap('right' if x<target else 'left',hold=.15,w=.06);lastmove=time.time()
    elif x is not None and abs(x-target)<=20:
     tap('z',hold=.15,w=.35);menu_stage='mercy';log('open mercy')
   elif menu_stage=='mercy':
    # Always try flee: while green the missing/hidden flee row makes this collapse to Spare;
    # once red, it is a guaranteed escape.
    tap('down',hold=.15,w=.08);tap('z',hold=.15,w=.4);log('flee/spare try')
    menu_stage='main'
  time.sleep(.06);continue
 # advance enemy/action writers
 if sy is not None and sy<400 and time.time()-lastz>.5:
  tap('z',hold=.11,w=.04);lastz=time.time()
 if time.time()-lastlog>5:log('idle','hp',hp,'sx',sx,'sy',sy,'stage',menu_stage);lastlog=time.time()
 time.sleep(.018)
print('END',drv.st().get('room_name'),drv.pos(),{k:drv.st().get(k) for k in ['hp','plot','in_battle','interact','dialogue','kills']})
drv.shot('runs/devin_swe1/refight_end.png')
