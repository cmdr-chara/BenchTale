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
# passive wait for text to finish
for i in range(6):
    obs=env.step({'keys':{},'hold_frames':30})[0]
    print('wait',i,'soul',S().get('soul_x'),S().get('soul_y'),'myfight',S().get('myfight'))
# try right, observe soul_x
for i in range(4):
    obs=env.press('right',10)
    print('right',i,'soul',S().get('soul_x'),S().get('soul_y'))
    if S().get('soul_x')==193:break
snap('xb7')
