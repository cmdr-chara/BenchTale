# Mad Dummy controller v2: continuous top-lane slalom. Dummy shots are aimed
# only when launched, so never standing still both avoids them and lets missed
# upward shots carry into Mad Dummy. Uses only harmless ACT/Check to pass turns.
import sys,time,math,ast
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
out=open('runs/devin_swe1/madsmart.log','w')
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
 # Exact-metadata model-predictive dodge: the patched perception bridge exports
 # [x,y,speed*10,direction,typecode]. Search two consecutive 5-frame input
 # quanta and maximize worst rectangular clearance along the resulting path.
 hp0=S().get('hp')
 cx0,cy0=320,282
 def bullets(bl):
  out=[]
  for b in bl:
   try:
    x=float(b[0])+10;y=float(b[1])+10
    sp=float(b[2])/10 if len(b)>2 else 0.0
    di=math.radians(float(b[3])) if len(b)>3 else 0.0
    bc=int(b[4]) if len(b)>4 else 0
    out.append((x,y,sp,di,bc))
   except Exception:pass
  return out
 def bpos(b,f):
  x,y,sp,di,bc=b
  vx=sp*math.cos(di);vy=-sp*math.sin(di)
  # negative friction: straight dummyshots accelerate +.15/frame, missiles +.1.
  acc=0.15 if bc==2 else (0.10 if bc==3 else 0.0)
  if acc and sp>0:
   ux=math.cos(di);uy=-math.sin(di)
   return (x+vx*f+0.5*acc*ux*f*f,y+vy*f+0.5*acc*uy*f*f)
  return (x+vx*f,y+vy*f)
 def clear(hx,hy,bx,by):
  ax=abs(bx-hx);ay=abs(by-hy);ox=18-ax;oy=18-ay
  if ox>0 and oy>0:return -min(ox,oy)*4
  return math.hypot(max(0,-ox),max(0,-oy))
 def pathscore(sx,sy,a1,a2,tr):
  # state coords are top-left; convert to center. Battle-box empirical margins.
  hx=sx+8;hy=sy+8;worst=999.0;risk=0.0
  seq=[a1]*5+[a2]*5
  for f,(dx,dy) in enumerate(seq,1):
   hx+=(dx*4);hy+=(dy*4)
   hx=max(238,min(402,hx));hy=max(248,min(392,hy))
   for b in tr:
    bx,by=bpos(b,f)
    cl=clear(hx,hy,bx,by)
    worst=min(worst,cl)
    if cl<9:risk+=(9-cl)*(11-f)
  home=math.hypot(hx-cx0,hy-cy0)
  edge=min(hx-238,402-hx,hy-248,392-hy)
  return worst*12-risk-home*.8+min(edge,30)*1.5,worst,risk
 def choose(sx,sy,tr):
  acts=[(dx,dy) for dx in (-1,0,1) for dy in (-1,0,1)]
  best=None
  for a1 in acts:
   for a2 in acts:
    sc,w,r=pathscore(sx,sy,a1,a2,tr)
    # favor changing direction less, but do not bias strongly toward stopping
    if a1==a2:sc+=1.0
    if best is None or sc>best[0]:best=(sc,a1,a2,w,r)
  _,a1,a2,w,r=best
  keys={};dx,dy=a1
  if dx>0:keys['right']=True
  elif dx<0:keys['left']=True
  if dy>0:keys['down']=True
  elif dy<0:keys['up']=True
  return keys,w,r,a1,a2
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
  tr=bullets(bl)
  # Static type-2 carrier phases are dialogue-locked; X skips the writer.
  if tr and all(b[2]<0.2 for b in tr) and i%8==0:
   press('x',3);step({},3);continue
  keys,w,r,a1,a2=choose(sx,sy,tr)
  if i%5==0:
   moving=sum(1 for b in tr if b[2]>.2)
   log('W',tag,i,'soul',sx,sy,'keys',keys,'n',len(bl),'mv',moving,'cl',round(w,1),'risk',round(r,1),'hp',s.get('hp'))
  step(keys,2)
 log('wave',tag,'timeout hp',S().get('hp'))
 return 'timeout'

def main():
 log('MADWEAVE start hp',S().get('hp'),'soul',S().get('soul_x'),S().get('soul_y'),'kills',S().get('kills'))
 for turn in range(60):
  if not S().get('in_battle'):
   log('BATTLE OVER hp',S().get('hp'),'plot',S().get('plot'),'kills',S().get('kills'));return 0
  log('turn',turn,'hp',S().get('hp'),'soul',S().get('soul_x'),S().get('soul_y'))
  if (S().get('hp') or 20)<=7:use_item()
  else:do_check()
  r=wave_weave(turn)
  if r=='over':return 0
  snap(f'madsmart{turn}')
 log('MADWEAVE max turns',S().get('hp'),S().get('in_battle'))
 return 1
if __name__=='__main__':sys.exit(main())
