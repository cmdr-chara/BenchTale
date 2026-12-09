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
# nudge right toward sparkle then interact
obs=env.step({'keys':{'right':True},'hold_frames':6})[0]
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':15})[0]
snap('xsave1')
log('first z done')
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':15})[0]
snap('xsave2')
log('second z done room',S().get('room_name'),'hp',S().get('hp'))
