# Real Mad Dummy pacifist controller: kind ACTs to advance turns; during bullet
# phases hold the high-middle lane and sidestep only for imminent shots so
# bottom-fired dummyshots continue upward into Mad Dummy.
import sys,time,math,ast
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
out=open('runs/devin_swe1/madauto.log','w')
def log(*a):
 m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def parse_blt(b):
 if isinstance(b,list):return b
 try:
  v=ast.literal_eval(str(b));return v if isinstance(v,list) else []
 except Exception:return []

env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=6,battle_step_frames=2)
env._attach()
for _ in range(40):
 try:_susp.resume(env._pid)
 except Exception:pass
env._paused=False
obs=env._obs(env.ipc.wait_state(timeout=15))
def S():return obs['state']
def step(keys={},hold=2):
 global obs
 obs=env.step({'keys':keys,'hold_frames':hold})[0]
 return obs
def press(k,frames=5):
 global obs
 obs=env.press(k,frames)
 return obs
def snap(n):
 try:Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
 except Exception:pass

def menu_nav(tx,ty):
 for _ in range(16):
  sx,sy=S().get('soul_x'),S().get('soul_y')
  if sx is None or sy is None:return False
  if abs(sx-tx)<4 and abs(sy-ty)<4:return True
  if sx!=tx:press('right' if sx<tx else 'left',4)
  elif sy!=ty:press('down' if sy<ty else 'up',4)
 return False

def in_menu():
 sx,sy=S().get('soul_x'),S().get('soul_y')
 return sy==446 and sx in (40,193,353,508)

def do_check():
 # ACT -> first enemy -> CHECK (upper-left act slot). Harmless and advances the turn.
 if not in_menu():
  press('x',5);step({},5)
 if not menu_nav(193,446):log('act navfail',S().get('soul_x'),S().get('soul_y'));return False
 press('z',5);step({},5)
 press('z',5);step({},5)
 ok=menu_nav(64,278)
 log('check actslot',ok,S().get('soul_x'),S().get('soul_y'))
 press('z',5);step({},10)
 return True

def dodge_wave(tag):
 global obs
 hp0=S().get('hp');mh0=str(S().get('monsterhp'))
 prev=[];still=0;lastsig=None
 for i in range(700):
  s=S();sx,sy=s.get('soul_x'),s.get('soul_y');bl=parse_blt(s.get('blt'))
  if not s.get('in_battle'):log('wave',tag,'battle over');return 'over'
  # turn ended when main menu heart returns
  if sy==446 and not bl:
   log('wave',tag,'end hp',hp0,'->',s.get('hp'),'monster',mh0,'->',s.get('monsterhp'))
   return s.get('hp')
  # textual interludes
  if sx in (None,-400) or s.get('myfight')==2:
   if i%5==0:press('z',3)
   else:step({},4)
   continue
  if sx is None or sy is None:step({},4);continue
  if not bl:
   # Attack finished but the post-attack writer/cutscene often keeps the soul
   # coordinates in the box. z is required to re-enter the menu phase.
   if i%4==0:press('z',3)
   else:step({},4)
   continue
  # Estimate velocities by nearest-neighbor matching.
  vels=[];used=set()
  for b in bl:
   try:bx,by=float(b[0]),float(b[1])
   except Exception:continue
   best=None;bd=99999
   for j,(px,py,*_r) in enumerate(prev):
    if j in used:continue
    d=(bx-px)**2+(by-py)**2
    if d<bd:bd=d;best=j
   if best is not None and bd<900:
    used.add(best);px,py=prev[best][:2];vels.append(((bx-px)/4.0,(by-py)/4.0,bx,by))
   else:vels.append((0,0,bx,by))
  pts=[(vx,vy,bx,by) for vx,vy,bx,by in vels]
  # Score 9 directions. Strongly prefer the high center launch lane; dodge only
  # when the predicted closest approach is actually dangerous.
  dirs=[(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
  bestsc=None
  for dx,dy in dirs:
   mag=math.hypot(dx,dy) or 1
   nx=sx+(dx/mag)*7.0;ny=sy+(dy/mag)*7.0
   # battle box approximate; edge penalty
   edge=0 if 242<nx<398 and 250<ny<395 else 500
   threat=0;mind=999
   for vx,vy,bx,by in pts:
    # predict 10 frames; fast shots dominate
    px=bx+vx*10;py=by+vy*10
    d=math.hypot(nx-px,ny-py)
    cd=math.hypot(nx-bx,ny-by)
    mind=min(mind,d,cd)
    spd=math.hypot(vx,vy)
    if spd>1.2 or cd<12:
     threat+=max(0,24-d)*3+max(0,15-cd)*8
   # high middle lane makes upward shots continue into the dummy, but do not
   # let the bias override an imminent hit.
   lane=math.hypot(nx-320,(ny-260)*0.35)*0.8
   sc=-threat-edge-lane+min(mind,40)*1.2
   if bestsc is None or sc>bestsc[0]:bestsc=(sc,dx,dy,mind)
  _,dx,dy,mind=bestsc
  keys={}
  if dx>0:keys['right']=True
  elif dx<0:keys['left']=True
  if dy>0:keys['down']=True
  elif dy<0:keys['up']=True
  if i%8==0:log('W',tag,i,'soul',sx,sy,'keys',keys,'mind',round(mind,1),'bl',[(round(p[2]),round(p[3])) for p in pts[:7]],'hp',s.get('hp'),'mh',s.get('monsterhp'))
  step(keys,2)
  prev=bl
 log('wave',tag,'timeout hp',S().get('hp'),'mh',S().get('monsterhp'))
 return 'timeout'

def main():
 log('MADAUTO start',S().get('hp'),S().get('monsterhp'),S().get('soul_x'),S().get('soul_y'),'kills',S().get('kills'))
 snap('mad_start_auto')
 for turn in range(18):
  if not S().get('in_battle'):log('BATTLE OVER plot',S().get('plot'),'hp',S().get('hp'),'kills',S().get('kills'));return 0
  log('turn',turn,'hp',S().get('hp'),'mh',S().get('monsterhp'),'soul',S().get('soul_x'),S().get('soul_y'))
  do_check()
  r=dodge_wave(turn)
  if r=='over':return 0
  snap(f'mad_turn{turn}')
 log('MADAUTO maxturns end',S().get('hp'),S().get('monsterhp'),S().get('in_battle'))
 return 1
if __name__=='__main__':sys.exit(main())
