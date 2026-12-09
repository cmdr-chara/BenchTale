import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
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
# navigate down to Exit in buy menu then back out of shop menu
for _ in range(1):
    obs=env.press('down',6)
    obs=env.step({'keys':{},'hold_frames':7})[0]
obs=env.press('z',6)  # exit buy
obs=env.step({'keys':{},'hold_frames':12})[0]
snap('xex1')
obs=env.press('x',6)  # maybe cancel
obs=env.step({'keys':{},'hold_frames':10})[0]
# walk south out of the shop
for _ in range(10):
    obs=env.step({'keys':{'down':True},'hold_frames':11})[0]
    if S().get('room_name')!='room_shop1':break
snap('xex2')
log('room',S().get('room_name'))
