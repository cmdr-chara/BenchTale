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
print('start soul',S().get('soul_x'),S().get('soul_y'),'dbg_z',S().get('dbg_zcheck'),S().get('dbg_zdirect'),'dbg_r',S().get('dbg_rcheck'),S().get('dbg_rdirect'))
obs=env.step({'keys':{'right':True},'hold_frames':3})[0]
print('during-right dbg_r',S().get('dbg_rcheck'),S().get('dbg_rdirect'),'soul',S().get('soul_x'))
obs=env.step({'keys':{'right':True},'hold_frames':3})[0]
print('right2 dbg_r',S().get('dbg_rcheck'),S().get('dbg_rdirect'),'soul',S().get('soul_x'))
# z test
obs=env.press('z',8)
print('after z soul',S().get('soul_x'),S().get('soul_y'),'myfight',S().get('myfight'))
snap('xb8_z')
