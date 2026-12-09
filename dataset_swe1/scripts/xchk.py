import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=4,battle_step_frames=2)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
s=obs['state']
print('room',s.get('room_name'),'hp',s.get('hp'),'plot',s.get('plot'),'kills',s.get('kills'),'inbattle',s.get('in_battle'),'gold',s.get('gold'),'lv',s.get('lv'))
Image.fromarray(np.array(obs['screen'])).save('runs/devin_swe1/xchk.png')
