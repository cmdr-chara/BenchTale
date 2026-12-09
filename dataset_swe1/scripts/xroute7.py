import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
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
# west across town2 then south
for _ in range(22):obs=env.step({'keys':{'left':True},'hold_frames':10})[0]
snap('xr7_west')
log('west done',S().get('room_name'))
for _ in range(12):obs=env.step({'keys':{'down':True},'hold_frames':10})[0]
snap('xr7_south')
log('south done',S().get('room_name'))
# now east along road level - weave up/down while easting
for i in range(30):
    r=S().get('room_name')
    for _ in range(8):
        obs=env.step({'keys':{'right':True},'hold_frames':11})[0]
        if S().get('room_name')!=r:break
    if S().get('room_name')!=r:log('ROOM CHANGED',S().get('room_name'));snap('xr6_newroom');break
    vd='up' if i%2 else 'down'
    for _ in range(2):obs=env.step({'keys':{vd:True},'hold_frames':7})[0]
    if i%5==4:snap(f'xr7_{i}')
    log('probe',i,S().get('room_name'),'inbattle',S().get('in_battle'))
    if S().get('in_battle') in (1,'1',True):log('BATTLE');break
log('end',S().get('room_name'))
