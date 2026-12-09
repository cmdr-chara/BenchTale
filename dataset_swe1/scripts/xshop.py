"""enter the snowdin shop."""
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
# walk up-left toward shop door then up into it
for _ in range(8):obs=env.step({'keys':{'left':True},'hold_frames':9})[0]
for _ in range(8):obs=env.step({'keys':{'up':True},'hold_frames':9})[0]
snap('xsh_door')
log('at door area')
for _ in range(5):obs=env.step({'keys':{'up':True},'hold_frames':9})[0]
snap('xsh_in')
log('room',S().get('room_name'))
