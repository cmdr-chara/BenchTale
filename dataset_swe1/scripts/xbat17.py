import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=4,battle_step_frames=3)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(n):Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
print('start soul',S().get('soul_x'),S().get('soul_y'),'mf',S().get('myfight'))
for i in range(14):
    mf=S().get('myfight')
    blt=S().get('blt')
    print(i,'mf',mf,'soul',S().get('soul_x'),S().get('soul_y'),'hp',S().get('hp'),'blt',str(blt)[:80])
    if mf==1:
        snap('xb17_bullet')
        break
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':20})[0]
snap('xb17_end')
print('msg tail',str(S().get('msg'))[-150:])
