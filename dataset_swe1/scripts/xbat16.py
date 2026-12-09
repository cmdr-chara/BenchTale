import sys,time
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
def snap(n):Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
print('start soul',S().get('soul_x'),S().get('soul_y'))
# down to Beckon, z
obs=env.press('down',8)
print('post-down soul',S().get('soul_x'),S().get('soul_y'))
obs=env.press('z',10)
print('post-z soul',S().get('soul_x'),S().get('soul_y'),'myfight',S().get('myfight'))
snap('xb16_after_beckon')
# advance result text
for i in range(4):
    obs=env.step({'keys':{},'hold_frames':30})[0]
    snap('xb16_txt%d'%i)
    print('txt',i,'soul',S().get('soul_x'),S().get('soul_y'),'myfight',S().get('myfight'),'hp',S().get('hp'))
print('msg tail',str(S().get('msg'))[-150:])
