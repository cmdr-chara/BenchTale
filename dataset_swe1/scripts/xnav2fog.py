"""town -> east corridor -> fogroom -> walk east into papyrus fight."""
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
log('start',S().get('room_name'))
# south a bit then east with vertical weaving
for _ in range(3):
    obs=env.step({'keys':{'down':True},'hold_frames':11})[0]
weave=0
for i in range(70):
    obs=env.step({'keys':{'right':True},'hold_frames':11})[0]
    r=S().get('room_name')
    if r!='room_tundra_town':
        log('reached',r,'at step',i)
        break
    if i%6==5:
        # weave vertically to slip through the pinch
        d='down' if weave%2==0 else 'up'
        obs=env.step({'keys':{d:True},'hold_frames':11})[0]
        weave+=1
        if weave%4==0:snap(f'xnav_{i}')
log('phase1 end room',S().get('room_name'))
snap('xnav_end')
