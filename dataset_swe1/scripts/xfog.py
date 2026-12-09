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
snap('xfog_start')
log('in',S().get('room_name'))
# continue east, z-advancing any dialog that pops
for i in range(70):
    obs=env.step({'keys':{'right':True},'hold_frames':11})[0]
    if i%4==3:
        obs=env.press('z',4)  # advance incidental text
    if i%10==9:
        snap(f'xfog{i}')
        log('east',i,S().get('room_name'),'inbattle',S().get('in_battle'))
    r=S().get('room_name')
    if r!='room_fogroom':log('ROOM CHANGED',r);snap('xfog_newroom');break
    if S().get('in_battle') in (1,'1',True):log('BATTLE');snap('xfog_battle');break
log('end',S().get('room_name'))
