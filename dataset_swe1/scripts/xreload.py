"""fresh boot -> continue -> verify snowdin save."""
import sys,time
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
# mash z through intro story
for i in range(30):
    obs=env.press('z',3)
    time.sleep(0.7)
    obs=env.step({'keys':{},'hold_frames':4})[0]
    r=S().get('room_name')
    if i%5==4:log('intro',i,r)
    if r not in ('room_introstory',):log('reached',r);break
snap('xreload_menu')
log('after-intro room',S().get('room_name'),'plot',S().get('plot'))
