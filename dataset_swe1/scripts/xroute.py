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
# south first
for _ in range(6):obs=env.step({'keys':{'down':True},'hold_frames':10})[0]
snap('xr_south')
log('south done',S().get('room_name'))
# then east long
for i in range(60):
    obs=env.step({'keys':{'right':True},'hold_frames':14})[0]
    if i%6==5:
        snap(f'xr{i}')
        log('east',i,S().get('room_name'),'inbattle',S().get('in_battle'))
        if S().get('in_battle') in (1,'1',True):log('BATTLE');break
        r=S().get('room_name')
        if r!='room_tundra_town':log('ROOM CHANGED',r);break
log('end',S().get('room_name'))
