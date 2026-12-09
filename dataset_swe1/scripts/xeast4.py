"""continue east through poffzone after greater dog victory."""
import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=5,battle_step_frames=3)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(n):Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
def log(*a):print(*a,flush=True)
log('start',S().get('room_name'),S().get('x'),S().get('y'),'hp',S().get('hp'),'kills',S().get('kills'),'plot',S().get('plot'))
snap('xe4_start')
# walk east; the dog should be gone now
for i in range(120):
    s=S()
    if s.get('x',999)>430:break
    obs=env.step({'keys':{'right':True},'hold_frames':10})[0]
log('after east1',S().get('x'),S().get('y'))
snap('xe4_east')
# continue east with vertical variation when stuck
import itertools
for attempt in range(40):
    s=S();x,y=s.get('x'),s.get('y')
    log('probe',attempt,x,y,s.get('room_name'))
    if s.get('room_name')!='room_tundra_poffzone':log('ROOM CHANGED');break
    for _ in range(14):
        obs=env.step({'keys':{'right':True},'hold_frames':10})[0]
        if S().get('x')!=x:break
    if S().get('x')==x:
        dy='down' if attempt%2==0 else 'up'
        for _ in range(4):obs=env.step({'keys':{dy:True},'hold_frames':8})[0]
    if (S().get('x') or 0)>600:break
snap('xe4_end')
log('end',S().get('room_name'),S().get('x'),S().get('y'))
