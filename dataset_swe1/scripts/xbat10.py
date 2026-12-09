import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np,time
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from undertale_bench.ipc import _focus_game,_os_key
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=6)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def S():return obs['state']
print('start soul',S().get('soul_x'),S().get('soul_y'))
# test 1: long hold right 15 frames
obs=env.step({'keys':{'right':True},'hold_frames':15})[0]
obs=env.step({'keys':{},'hold_frames':10})[0]
print('long-hold soul',S().get('soul_x'),S().get('soul_y'))
# test 2: OS-level key injection
_focus_game()
_os_key('right',True)
time.sleep(0.15)
_os_key('right',False)
time.sleep(0.3)
obs=env.step({'keys':{},'hold_frames':5})[0]
print('os-key soul',S().get('soul_x'),S().get('soul_y'))
