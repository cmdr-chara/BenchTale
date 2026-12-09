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
# north through gap then east, alternating exploration
moves=[('up',8),('right',12),('up',6),('right',20),('down',4),('right',30)]
for mi,(d,n) in enumerate(moves):
    for _ in range(n):
        obs=env.step({'keys':{d:True},'hold_frames':10})[0]
    snap(f'xr2_{mi}{d}')
    log('seg',mi,d,'room',S().get('room_name'),'inbattle',S().get('in_battle'))
    if S().get('in_battle') in (1,'1',True):log('BATTLE');break
    if S().get('room_name')!='room_tundra_town':log('ROOM CHANGED',S().get('room_name'));break
log('end',S().get('room_name'))
