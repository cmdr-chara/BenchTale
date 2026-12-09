import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
import win32gui
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=4,battle_step_frames=4)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(name):
    global obs
    Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{name}.png')
# use harness press() - proper edge presses. advance text first with z, then navigate
obs=env.press('z',5)
snap('xb4_z1')
obs=env.press('right',5)
snap('xb4_right')
s=obs['state']
print('msg tail',str(s.get('msg'))[-100:])
