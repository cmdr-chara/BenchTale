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
for mi in range(10):
    vd='up' if mi%2==0 else 'down'
    for _ in range(3):obs=env.step({'keys':{vd:True},'hold_frames':9})[0]
    for _ in range(9):obs=env.step({'keys':{'right':True},'hold_frames':9})[0]
    r=S().get('room_name')
    snap(f'xr5_{mi}')
    log('probe',mi,vd,r,'inbattle',S().get('in_battle'))
    if r!='room_tundra_town2':log('ROOM CHANGED',r);break
    if S().get('in_battle') in (1,'1',True):log('BATTLE');break
log('end',S().get('room_name'))
