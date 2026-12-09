import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=6,battle_step_frames=6)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(name):
    Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{name}.png')
def S():return obs['state']
print('start soul',S().get('soul_x'),S().get('soul_y'))
obs=env.press('right',8)
print('lite right soul',S().get('soul_x'),S().get('soul_y'))
snap('xb11')
