import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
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
for i in range(3):
    obs=env.press('right',8)
    snap('xb6_r%d'%i)
    s=obs['state']
    print(i,'flags0-8',str(s.get('flags_csv'))[:20],'myfight',s.get('myfight'),'hp',s.get('hp'),'inbattle',s.get('in_battle'))
