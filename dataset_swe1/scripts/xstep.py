"""interactive-style single-step driver - args: sequence of presses"""
import sys,time,ast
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
def snap(n):Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
seq=sys.argv[1] if len(sys.argv)>1 else 'z'
tag=sys.argv[2] if len(sys.argv)>2 else 'xs'
for i,k in enumerate(seq.split(',')):
    if k.startswith('w'):
        obs=env.step({'keys':{},'hold_frames':int(k[1:] or 20)})[0]
    else:
        obs=env.press(k,8)
    print(k,'soul',S().get('soul_x'),S().get('soul_y'),'mf',S().get('myfight'),'hp',S().get('hp'),'blt',str(S().get('blt'))[:40])
snap(tag)
print('done soul',S().get('soul_x'),S().get('soul_y'),'inbattle',S().get('in_battle'))
