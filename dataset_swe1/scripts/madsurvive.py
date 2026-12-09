# Mad Dummy survival controller v3.
# Operator-informed model: fixed long survival script; homing missiles have
# limited turn rate and only limited homing juice, so perpendicular motion is
# the correct dodge. Uses exact continuous key state through the bridge rather
# than env.step's release+passive frames.
import sys,time,math,ast,os
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from undertale_bench.ipc import _os_key,_focus_game
try:
 from PIL import Image
except Exception:
 Image=None

out=open('runs/devin_swe1/madsurvive.log','w')
def log(*a):
 m=' '.join(str(x) for x in a)
 print(m,flush=True);out.write(m+'\n');out.flush()

def parse_blt(b):
 if isinstance(b,list):return b
 try:
  v=ast.literal_eval(str(b));return v if isinstance(v,list) else []
 except Exception:return []

env=UndertaleEnv(mode='lite',obs_screen=False,step_frames=4,battle_step_frames=2)
env._attach()
# Normalize suspension state: make sure the process is running once, then freeze it.
for _ in range(20):
 try:_susp.resume(env._pid)
 except Exception:pass
try:_susp.suspend(env._pid)
except Exception:pass
env._paused=True
obs=env._obs(env.ipc.wait_state(timeout=15))

def S():return obs['state']
def snap(n):
 if Image is None:return
 try:
  env.resume();time.sleep(.05)
  from undertale_bench import window as _window
  im=_window.grab(env._rect)
  Image.fromarray(im).save(f'runs/devin_swe1/{n}.png')
  env.pause()
 except Exception:pass

def ctrl(keys={},frames=3):
 """Apply a complete key state for exactly frames of game time, then freeze."""
 global obs
 # Write while frozen whenever possible; this makes the first resumed frame use
 # the intended state, with no release/passive tail.
 try:
  seq=env.ipc.send_keys(keys)
 except Exception:
  try:_susp.resume(env._pid)
  except Exception:pass
  time.sleep(.02)
  seq=env.ipc.send_keys(keys)
 try:_susp.resume(env._pid)
 except Exception:pass
 env._paused=False
 env.ipc.wait_ack(seq,timeout=5)
 st=env.ipc.wait_frames(frames,timeout=8)
 try:_susp.suspend(env._pid)
 except Exception:pass
 env._paused=True
 obs=env._obs(st)
 return obs

def tap(k,hold=1,rest=3):
 ctrl({k:True},hold)
 return ctrl({},rest)

def release():
 try:env.ipc.send_keys({})
 except Exception:pass

def in_menu():
 sx,sy=S().get('soul_x'),S().get('soul_y')
 return sy==446 and sx in (40,193,353,508)

def ostap(k,wait=.24,hold=.075):
 """Real OS key tap for menu edges. Battle menus do not observe the bridge's
 arrow key presses on this runtime, while continuous in-box movement does."""
 global obs
 try:_susp.resume(env._pid)
 except Exception:pass
 env._paused=False
 _focus_game()
 _os_key(k,True);time.sleep(hold);_os_key(k,False)
 time.sleep(wait)
 try:_susp.suspend(env._pid)
 except Exception:pass
 env._paused=True
 obs=env._obs(env.ipc.wait_state(timeout=5))
 return obs

def menu_nav(tx,ty,tries=24):
 for _ in range(tries):
  sx,sy=S().get('soul_x'),S().get('soul_y')
  if sx is None or sy is None:return False
  if abs(sx-tx)<5 and abs(sy-ty)<5:return True
  if sx!=tx:ostap('right' if sx<tx else 'left',.12)
  elif sy!=ty:ostap('down' if sy<ty else 'up',.12)
 return False

def advance_text(maxn=80):
 for i in range(maxn):
  if in_menu() or not S().get('in_battle'):return True
  # Battle writers respond to real z taps; held/mashed z can overshoot menus,
  # so tap once and wait for the line/page state to settle.
  ostap('z',.42)
 return in_menu()

def do_check():
 if not in_menu():advance_text()
 if not in_menu():return False
 if not menu_nav(193,446):
  log('act navfail',S().get('soul_x'),S().get('soul_y'));return False
 # Verified live sequence: ACT main -> enemy target -> act list with Check
 # already focused in the upper-left. Three deliberate z presses.
 ostap('z',.35)
 ostap('z',.35)
 ok=(S().get('soul_x'),S().get('soul_y'))==(64,278)
 log('check actslot',ok,S().get('soul_x'),S().get('soul_y'))
 ostap('z',.45)
 return True

def use_item():
 if not in_menu():advance_text()
 if not in_menu():return False
 if not menu_nav(353,446):return False
 hp0=S().get('hp')
 ostap('z',.35)
 # Inventory slot 0 is Tough Glove; first healing item is one row below.
 ostap('down',.15)
 ostap('z',.65)
 log('item use hp',hp0,'->',S().get('hp'),'items',S().get('items_csv'))
 return True

# 8-way actions. Diagonal components are unnormalized in Undertale.
ACTS=np.array([(dx,dy) for dx in (-1,0,1) for dy in (-1,0,1)],dtype=np.float32)
# All three-chunk sequences. Replanning every 3 frames makes the first chunk
# the only committed part; the rest is a prediction of near-future maneuvering.
CHUNK=4;H=12
SEQ=np.array([(ACTS[i],ACTS[j],ACTS[k]) for i in range(9) for j in range(9) for k in range(9)],dtype=np.float32) # n,3,2
NSEQ=len(SEQ)
SOULSPEED=3.55
XMIN,XMAX=228.0,395.0
YMIN,YMAX=201.0,373.0
CXMIN,CXMAX=XMIN+8.0,XMAX+8.0
CYMIN,CYMAX=YMIN+8.0,YMAX+8.0

def wrapdeg(a):
 return (a+180.0)%360.0-180.0

def bullet_list(raw):
 out=[]
 for b in raw:
  try:
   x=float(b[0])+10.0;y=float(b[1])+10.0
   sp=float(b[2])/10.0 if len(b)>2 else 0.0
   di=float(b[3]) if len(b)>3 else 0.0
   bc=int(b[4]) if len(b)>4 else 0
   out.append((x,y,sp,di,bc))
  except Exception:pass
 return out

def simulate(sx,sy,bl):
 """Vectorized three-action MPC. Returns per-sequence score and diagnostics."""
 n=NSEQ
 # heart centers for every candidate sequence
 hx=np.full(n,float(sx)+8.0,dtype=np.float32)
 hy=np.full(n,float(sy)+8.0,dtype=np.float32)
 worst=np.full(n,999.0,dtype=np.float32)
 risk=np.zeros(n,dtype=np.float32)
 perpbonus=np.zeros(n,dtype=np.float32)
 # split bullets: missiles homing depend on candidate heart path, others do not
 homing=[b for b in bl if b[4]==3 and b[2]>0.05]
 other=[b for b in bl if not (b[4]==3 and b[2]>0.05)]
 # static/straight bullet trajectories are candidate-independent
 straight=[]
 for x,y,sp,di,bc in other:
  rad=math.radians(di);vx=sp*math.cos(rad);vy=-sp*math.sin(rad)
  acc=0.15 if bc==2 else (0.08 if bc in (3,4) else 0.0)
  ux=math.cos(rad);uy=-math.sin(rad)
  arr=[]
  for f in range(1,H+1):
   if acc and sp>0:
    arr.append((x+vx*f+0.5*acc*ux*f*f,y+vy*f+0.5*acc*uy*f*f,bc))
   else:arr.append((x+vx*f,y+vy*f,bc))
  straight.append(arr)
 # homing missile state replicated per candidate
 mh=[]
 if homing:
  mh=np.array([[[x,y,sp,di] for x,y,sp,di,bc in homing] for _ in range(n)],dtype=np.float32) # n,m,4
 # time-integrated simulation
 for f in range(1,H+1):
  ai=min((f-1)//CHUNK,2)
  dx=SEQ[:,ai,0];dy=SEQ[:,ai,1]
  hx=np.clip(hx+dx*SOULSPEED,CXMIN,CXMAX)
  hy=np.clip(hy+dy*SOULSPEED,CYMIN,CYMAX)
  # straight bullets
  for arr in straight:
   bx,by,bc=arr[f-1]
   adx=np.abs(bx-hx);ady=np.abs(by-hy)
   lim=18.0 if bc!=1 else 15.0
   ox=lim-adx;oy=lim-ady
   inside=(ox>0)&(oy>0)
   cl=np.where(inside,-np.minimum(ox,oy)*4.0,np.hypot(np.maximum(0,-ox),np.maximum(0,-oy)))
   worst=np.minimum(worst,cl)
   risk+=np.where(cl<10,(10-cl)*(H+2-f),0)
  # homing missiles, hard turn-rate limited. Conservative worst case: homing
  # remains active over this short horizon. 4deg/frame is the operator-provided
  # upper turn rate; acceleration continues.
  if homing:
   pos=mh[:,:,:2];sp=mh[:,:,2];di=mh[:,:,3]
   dxs=(hx[:,None]-pos[:,:,0]);dys=(hy[:,None]-pos[:,:,1])
   want=np.degrees(np.arctan2(-dys,dxs))
   diff=(want-di+180.0)%360.0-180.0
   turn=np.clip(diff,-4.0,4.0)
   di=di+turn
   sp=sp+0.10
   rad=np.radians(di)
   pos=pos.copy()
   pos[:,:,0]+=sp*np.cos(rad)
   pos[:,:,1]+=-sp*np.sin(rad)
   mh=np.concatenate([pos,sp[:,:,None],di[:,:,None]],axis=2).astype(np.float32)
   adx=np.abs(pos[:,:,0]-hx[:,None]);ady=np.abs(pos[:,:,1]-hy[:,None])
   lim=18.0
   ox=lim-adx;oy=lim-ady
   inside=(ox>0)&(oy>0)
   cl=np.where(inside,-np.minimum(ox,oy)*4.0,np.hypot(np.maximum(0,-ox),np.maximum(0,-oy)))
   cmin=cl.min(axis=1)
   worst=np.minimum(worst,cmin)
   risk+=np.where(cl<10,(10-cl)*(H+2-f),0).sum(axis=1)
   # Reward lateral/perpendicular motion relative to threatening missile flight,
   # especially early in the committed first chunk. Never parallel.
   if f<=6:
    hv=np.stack([dx,dy],axis=1)
    mv=np.stack([np.cos(rad),-np.sin(rad)],axis=2) # n,m,2
    hn=np.linalg.norm(hv,axis=1,keepdims=True)+1e-5
    mn=np.linalg.norm(mv,axis=2,keepdims=True)+1e-5
    dot=np.abs((hv[:,None,:]*mv).sum(axis=2)/(hn*mn[:,:,0]))
    dist=np.hypot(pos[:,:,0]-hx[:,None],pos[:,:,1]-hy[:,None])
    threat=(dist<130).astype(np.float32)
    perpbonus+=((1.0-dot)*threat*(7-f)).sum(axis=1)
 edge=np.minimum.reduce([hx-CXMIN,CXMAX-hx,hy-CYMIN,CYMAX-hy])
 home=np.hypot(hx-320,hy-292)
 moving=(np.abs(SEQ[:,0,0])+np.abs(SEQ[:,0,1]))>0
 # Corner avoidance matters, but center bias must not prevent sidesteps.
 score=worst*18.0-risk+np.minimum(edge,28)*2.2-home*.55+perpbonus*1.7
 score+=np.where(moving,2.0,-6.0)
 return score,worst,risk,edge

def choose(sx,sy,bl):
 if not bl:return {},999,0,(0,0),0
 score,worst,risk,edge=simulate(sx,sy,bl)
 bi=int(np.argmax(score))
 a=SEQ[bi,0];dx=int(a[0]);dy=int(a[1])
 keys={}
 if dx>0:keys['right']=True
 elif dx<0:keys['left']=True
 if dy>0:keys['down']=True
 elif dy<0:keys['up']=True
 return keys,float(worst[bi]),float(risk[bi]),(dx,dy),float(score[bi])

def wave_weave(tag):
 hp0=S().get('hp');static_count=0
 type_seen={}
 for i in range(1200):
  s=S();sx,sy=s.get('soul_x'),s.get('soul_y');raw=parse_blt(s.get('blt'));bl=bullet_list(raw)
  for b in bl:type_seen[b[4]]=type_seen.get(b[4],0)+1
  if not s.get('in_battle'):
   log('wave',tag,'battle over');return 'over'
  if sy==446 and not bl:
   log('wave',tag,'end hp',hp0,'->',s.get('hp'),'types',type_seen)
   return s.get('hp')
  if sx in (None,-400) or sy is None:
   if i%2==0:ostap('z',.35)
   else:ctrl({},3)
   continue
  if not bl:
   if i%2==0:ostap('z',.35)
   else:ctrl({},3)
   continue
  moving=sum(1 for b in bl if b[2]>.2)
  if moving==0:
   static_count+=1
   if static_count<10 or static_count%4 in (0,1):
    ostap('x',.24);continue
   if static_count%4==2:
    ostap('z',.32);continue
  else:static_count=0
  keys,w,r,a,sc=choose(sx,sy,bl)
  if i%5==0:
   counts={}
   for b in bl:counts[b[4]]=counts.get(b[4],0)+1
   ex=[]
   for b in bl[:5]:ex.append([round(b[0],1),round(b[1],1),round(b[2],1),round(b[3],1),b[4]])
   log('W',tag,i,'soul',sx,sy,'keys',keys,'n',len(bl),'mv',moving,'tc',counts,'cl',round(w,1),'risk',round(r,1),'hp',s.get('hp'),'ex',ex)
  ctrl(keys,3)
 log('wave',tag,'timeout hp',S().get('hp'))
 return 'timeout'

def start_battle():
 global obs
 for i in range(80):
  if S().get('in_battle'):
   log('battle entered frame',S().get('frame'),'hp',S().get('hp'))
   return True
  if i%4==0:tap('z',1,3)
  else:ctrl({},5)
  if i==30:
   log('bridge z not entering battle; trying one OS z')
   try:_susp.resume(env._pid)
   except Exception:pass
   _focus_game();_os_key('z',True);time.sleep(.11);_os_key('z',False);time.sleep(.6)
   try:_susp.suspend(env._pid)
   except Exception:pass
   obs=env._obs(env.ipc.wait_state(timeout=5))
 return bool(S().get('in_battle'))

def main():
 log('MADSURVIVE start room',S().get('room_name'),'hp',S().get('hp'),'plot',S().get('plot'),'kills',S().get('kills'),'battle',S().get('in_battle'))
 if not S().get('in_battle') and not start_battle():
  log('failed to enter battle',S().get('room_name'),S().get('msg'));return 2
 for turn in range(70):
  if not S().get('in_battle'):
   log('BATTLE OVER hp',S().get('hp'),'plot',S().get('plot'),'kills',S().get('kills'),'room',S().get('room_name'))
   release();return 0
  log('turn',turn,'hp',S().get('hp'),'soul',S().get('soul_x'),S().get('soul_y'),'mh',S().get('monsterhp'))
  raw0=parse_blt(S().get('blt'))
  inwave=bool(raw0) or (S().get('soul_y') is not None and S().get('soul_y')<430 and S().get('soul_x') not in (None,-400))
  if not inwave:
   if (S().get('hp') or 20)<=15:use_item()
   else:do_check()
  else:log('joining active wave at turn',turn)
  r=wave_weave(turn)
  if r=='over':
   release();return 0
  if (S().get('hp') or 0)<=0:
   log('died at turn',turn);release();return 3
  if turn%5==0:snap(f'madsurvive{turn}')
 release()
 log('MADSURVIVE max turns',S().get('hp'),S().get('in_battle'))
 return 1

if __name__=='__main__':
 try:sys.exit(main())
 finally:release()
