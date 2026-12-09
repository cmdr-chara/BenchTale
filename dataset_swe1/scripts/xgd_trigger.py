import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=5,battle_step_frames=3)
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
log('start',S().get('px'),S().get('py'))
# wiggle around the corner area + interact, hunting the trigger
moves=['right','right','down','right','up','right','down','down','right','right','up','right']
for i,mv in enumerate(moves*3):
    if S().get('in_battle') in (1,'1',True):
        log('BATTLE TRIGGERED at',S().get('px'),S().get('py'))
        snap('xgt_battle')
        break
    obs=env.step({'keys':{mv:True},'hold_frames':6})[0]
    obs=env.step({'keys':{},'hold_frames':2})[0]
    if i%4==3:
        obs=env.press('z',5)
        obs=env.step({'keys':{},'hold_frames':4})[0]
        # dismiss any text
        obs=env.press('z',4)
    if i%8==0:log('at',S().get('px'),S().get('py'))
log('end',S().get('px'),S().get('py'),'inbattle',S().get('in_battle'))
snap('xgt_end')
