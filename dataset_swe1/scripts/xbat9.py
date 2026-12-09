import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=6)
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
# currently in target select (presumably). test down arrow
obs=env.press('down',10)
print('after down soul',S().get('soul_x'),S().get('soul_y'))
snap('xb9_down')
obs=env.press('right',10)
print('after right soul',S().get('soul_x'),S().get('soul_y'))
snap('xb9_right')
obs=env.press('x',10)
print('after x soul',S().get('soul_x'),S().get('soul_y'))
snap('xb9_x')
obs=env.press('right',10)
print('after right2 soul',S().get('soul_x'),S().get('soul_y'))
snap('xb9_right2')
