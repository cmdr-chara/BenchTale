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
for d,n in [('left',10),('down',10),('left',6),('down',8),('right',4),('down',8)]:
    for _ in range(n):
        obs=env.step({'keys':{d:True},'hold_frames':10})[0]
        if S().get('room_name')!='room_tundra_garage':break
    r=S().get('room_name')
    log(d,'room',r)
    if r!='room_tundra_garage':log('OUT',r);snap('xesc_out');break
snap('xesc_end')
log('end',S().get('room_name'))
