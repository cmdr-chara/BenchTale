# Real-time-frame replay of LucasWills fire6 segment. Unlike tas_fire6_replay,
# the clock advances through steam arcs: inputs held at landing matter.
import sys,time,os
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import numpy as np
import drv,nav_direct
from undertale_bench.ipc import _os_key,_focus_game
KEYS=('left','right','up','down','z','x','c','enter','shift','ctrl','f4')
COLS=['L','U','R','D','z','x','c','enter','shift','ctrl']
KMAP={'L':'left','U':'up','R':'right','D':'down'}
actions=np.load('tas_data/tpe_actions.npz')['actions']
START=int(os.environ.get('TAS_START','55539'))
END=int(os.environ.get('TAS_END','56150'))
def log(*a):print(*a,flush=True)
def keys_at(idx):
 row=actions[max(0,min(len(actions)-1,idx))]
 return tuple(sorted(KMAP[c] for c,v in zip(COLS,row) if v and c in KMAP))
class Sender:
 def __init__(self):self.held=None
 def send(self,keys):
  keys=tuple(sorted(keys))
  if keys==self.held:return
  drv.env.ipc.send_keys({k:(k in keys) for k in KEYS});self.held=keys
 def release(self):
  drv.env.ipc.send_keys({k:False for k in KEYS});self.held=None
def tapz():
 _focus_game();_os_key('z',True);time.sleep(.07);_os_key('z',False);time.sleep(.16)
def preposition():
 log('preposition start',drv.pos())
 for target in [(240,243),(184,261),(142,279),(106,282)]:
  r=nav_direct.nav(target[0],target[1],tol=4,timeout=7)
  log('pre wp',target,r,drv.pos(),drv.st().get('room_name'))
def main():
 drv.attach();send=Sender();log('attach',drv.st().get('room_name'),drv.pos(),'start',START)
 if drv.pos()[0] is not None and (abs(drv.pos()[0]-106)>12 or abs(drv.pos()[1]-282)>12):preposition()
 # settle exactly near save and clear any interaction
 send.release();time.sleep(.2)
 for _ in range(2):
  if drv.st().get('mv')!=1:tapz()
 log('begin pos',drv.pos())
 consumed=0;basegf=None;maxidx=START;t0=time.time();lastlog=0;lastz=0;lastshot=0;paused_battle=False
 while time.time()-t0<180:
  s=drv.st();room=s.get('room_name')
  if s.get('in_battle') or room=='room_battle':
   if not paused_battle:log('BATTLE at idx',maxidx,'pos',drv.pos());paused_battle=True
   send.release();drv.flee();log('fled',drv.st().get('room_name'),drv.pos())
   # reset frame baseline so battle duration does not consume overworld TAS time
   basegf=None;paused_battle=False;continue
  p=drv.pos();idx=START+consumed;maxidx=max(maxidx,idx)
  if room not in ('room_fire6','room_fire6A',None) and idx>56000:
   log('SUCCESS_ROOM',room,p,'idx',idx,'maxidx',maxidx,'plot',s.get('plot'),'hp',s.get('hp'))
   send.release();return True
  if (s.get('dialogue') or s.get('choicer')) and time.time()-lastz>.35:
   tapz();lastz=time.time()
  gf=s.get('frame')
  if gf is None:time.sleep(.01);continue
  if basegf is None:basegf=gf
  # Real TAS time: steam arcs, dialogue and room fades all consume input frames.
  # Battles are the sole exception because their timing/RNG is not reproducible.
  target_consumed=max(0,int(gf-basegf))
  consumed=max(consumed,target_consumed)
  idx=START+consumed;maxidx=max(maxidx,idx)
  if idx<=END:send.send(keys_at(idx))
  else:
   send.release();log('INPUT_END without exit',p,room,'idx',idx,'hp',s.get('hp'));return False
  now=time.time()
  if now-lastlog>.5:
   log('idx',idx,'pos',p,'room',room,'keys',send.held,'mv',s.get('mv'),'in',s.get('interact'),'dlg',s.get('dialogue'),'hp',s.get('hp'))
   lastlog=now
  if now-lastshot>5:
   try:drv.shot('runs/devin_swe1/tasf6rt_%d.png'%int(now%100000))
   except Exception:pass
   lastshot=now
  time.sleep(.004)
 log('TIMEOUT',drv.st().get('room_name'),drv.pos(),'maxidx',maxidx)
 send.release();return False
if __name__=='__main__':
 ok=main()
 s=drv.st();log('FINAL',s.get('room_name'),drv.pos(),'hp',s.get('hp'),'kills',s.get('kills'),'items',s.get('items_csv'),'plot',s.get('plot'),'objs',s.get('objs'))
 try:drv.shot('runs/devin_swe1/tasf6rt_end.png')
 except Exception:pass
