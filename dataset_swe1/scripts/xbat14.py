import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from undertale_bench.ipc import _focus_game,_os_key,_game_foreground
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
# cancel to main menu
obs=env.press('x',8)
print('post-x soul',S().get('soul_x'),S().get('soul_y'))
# passive wait so menu settles
obs=env.step({'keys':{},'hold_frames':30})[0]
print('post-wait soul',S().get('soul_x'),S().get('soul_y'))
# now bridge right press in main menu
obs=env.press('right',8)
print('bridge-right soul',S().get('soul_x'),S().get('soul_y'))
snap('xb14_br')
# if still 40 try os keys with focus
_focus_game()
time.sleep(0.4)
_os_key('right',True);time.sleep(0.09);_os_key('right',False)
time.sleep(0.4)
obs=env.step({'keys':{},'hold_frames':4})[0]
print('os-right soul',S().get('soul_x'),S().get('soul_y'))
snap('xb14_os')
