# Mad Dummy controller v2: continuous top-lane slalom. Dummy shots are aimed
# only when launched, so never standing still both avoids them and lets missed
# upward shots carry into Mad Dummy. Uses only harmless ACT/Check to pass turns.
import sys,time,math,ast
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
out=open('runs/devin_swe1/madcircle.log','w')
def log(*a):
 m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def parse_blt(b):
 if isinstance(b,list):return b
 try:
  v=ast.literal_eval(str(b));return v if isinstance(v,list) else []
 except Exception:return []
env=UndertaleEnv(mode='lite',obs_screen=False,step_frames=6,battle_step_frames=2)
env._attach()
for _ in range(40):
 try:_susp.resume(env._pid)
 except Exception:pass
env._paused=False
obs=env._obs(env.ipc.wait_state(timeout=15))
def S():return obs['state']
def step(keys={},hold=2):
 global obs;obs=env.step({'keys':keys,'hold_frames':hold})[0];return obs
def press(k,frames=5):
 global obs;obs=env.press(k,frames);return obs
def snap(n):
 try:Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
 except Exception:pass

def menu_nav(tx,ty):
 for _ in range(18):
  sx,sy=S().get('soul_x'),S().get('soul_y')
  if sx is None or sy is None:return False
  if abs(sx-tx)<5 and abs(sy-ty)<5:return True
  if sx!=tx:press('right' if sx<tx else 'left',4)
  elif sy!=ty:press('down' if sy<ty else 'up',4)
 return False

def in_menu():
 sx,sy=S().get('soul_x'),S().get('soul_y')
 return sy==446 and sx in (40,193,353,508)

def advance_text(maxn=30):
 for i in range(maxn):
  if in_menu() or not S().get('in_battle'):return True
  sx=S().get('soul_x')
  # z through writers; passive steps during fades
  if i%2==0:press('z',3)
  else:step({},4)
 return in_menu()

def do_check():
 if not in_menu():advance_text()
 if not in_menu():return False
 if not menu_nav(193,446):log('act navfail',S().get('soul_x'),S().get('soul_y'));return False
 press('z',5);step({},5)
 # If enemy target page is up, confirm the only enemy.
 press('z',5);step({},5)
 ok=menu_nav(64,278)
 log('check actslot',ok,S().get('soul_x'),S().get('soul_y'))
 press('z',5);step({},8)
 return True

def use_item():
 # ITEM -> first healing item. Inventory slot 0 is equipment/gag, slot1 is Bisicle.
 if not in_menu():advance_text()
 if not menu_nav(353,446):return False
 press('z',5);step({},5)
 # move down one row to first healing item, then z. If layout differs this is
 # still safer than starving: verify hp/items in logs after use.
 press('down',4);step({},3)
 press('z',5);step({},10)
 log('item attempted hp',S().get('hp'),'items',S().get('items_csv'))
 return True

def wave_weave(tag):
 # Circular weaving. Horizontal-only weaving is safe against top/bottom shots
 # but walks along the velocity vector of side shots; a moving circular target
 # is perpendicular often enough that the one-time aimed shots usually miss.
 hp0=S().get('hp')
 angle=0.0; direction=1
 for i in range(900):
  s=S();sx,sy=s.get('soul_x'),s.get('soul_y');bl=parse_blt(s.get('blt'))
  if not s.get('in_battle'):log('wave',tag,'battle over');return 'over'
  if sy==446 and not bl:
   log('wave',tag,'end hp',hp0,'->',s.get('hp'))
   return s.get('hp')
  if sx in (None,-400) or sy is None:
   if i%4==0:press('z',3)
   else:step({},4)
   continue
  if not bl:
   if i%4==0:press('z',3)
   else:step({},4)
   continue
  # Follow an ellipse inside the bullet box. One control step is about five
  # game frames; 0.42 rad moves the target roughly one heart-speed step.
  angle += 0.42*direction
  cx,cy,rx,ry=320,315,48,38
  tx=cx+rx*math.cos(angle); ty=cy+ry*math.sin(angle)
  keys={}
  if tx-sx>4:keys['right']=True
  elif sx-tx>4:keys['left']=True
  if ty-sy>4:keys['down']=True
  elif sy-ty>4:keys['up']=True
  if not keys:keys={'right' if math.cos(angle)>0 else 'left':True}
  # Very close projectiles (including stationary carrier bullets) get one
  # direct avoidance step, then the ellipse naturally reacquires.
  best=None;bd=999
  for b in bl:
   try:bx,by=float(b[0]),float(b[1])
   except Exception:continue
   dd=math.hypot(bx-sx,by-sy)
   if dd<bd:bd=dd;best=(bx,by)
  if best and bd<30:
   bx,by=best
   keys={}
   if abs(sx-bx)>abs(sy-by):keys['right' if sx<bx else 'left']=True
   else:keys['down' if sy<by else 'up']=True
   # reverse orbit direction after close calls to reduce rhythmic tracking
   if bd<20:direction*=-1
  if i%10==0:log('W',tag,i,'soul',sx,sy,'keys',keys,'n',len(bl),'bd',round(bd,1),'hp',s.get('hp'))
  step(keys,2)
 log('wave',tag,'timeout hp',S().get('hp'))
 return 'timeout'

def main():
 log('MADWEAVE start hp',S().get('hp'),'soul',S().get('soul_x'),S().get('soul_y'),'kills',S().get('kills'))
 for turn in range(30):
  if not S().get('in_battle'):
   log('BATTLE OVER hp',S().get('hp'),'plot',S().get('plot'),'kills',S().get('kills'));return 0
  log('turn',turn,'hp',S().get('hp'),'soul',S().get('soul_x'),S().get('soul_y'))
  if (S().get('hp') or 20)<=7 and turn>0:use_item()
  else:do_check()
  r=wave_weave(turn)
  if r=='over':return 0
  snap(f'madcircle{turn}')
 log('MADWEAVE max turns',S().get('hp'),S().get('in_battle'))
 return 1
if __name__=='__main__':sys.exit(main())
