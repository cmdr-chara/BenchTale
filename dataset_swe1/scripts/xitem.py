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
def snap(n):Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
print('start soul',S().get('soul_x'),S().get('soul_y'),'items',S().get('items_csv'))
# navigate to ITEM x353
for _ in range(8):
    sx,sy=S().get('soul_x'),S().get('soul_y')
    if sy!=446 or sx==353:break
    obs=env.press('right' if sx<353 else 'left',6)
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':10})[0]
print('item menu soul',S().get('soul_x'),S().get('soul_y'))
snap('xitem_menu')
