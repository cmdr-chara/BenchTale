import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np,time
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
    Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{name}.png')
def keys(k,n=4,rest=8):
    global obs
    obs=env.step({'keys':k,'hold_frames':n})[0]
    obs=env.step({'keys':{},'hold_frames':rest})[0]
# cancel with x first
keys({'x':True})
snap('xb3_afterx')
# press right once and screenshot to see cursor movement
keys({'right':True})
snap('xb3_r1')
keys({'right':True})
snap('xb3_r2')
