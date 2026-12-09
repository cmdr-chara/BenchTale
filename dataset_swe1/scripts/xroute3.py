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
moves=[('right',25),('up',10),('right',25),('down',8),('right',25),('up',12),('right',20)]
for mi,(d,n) in enumerate(moves):
    moved=False
    for _ in range(n):
        obs=env.step({'keys':{d:True},'hold_frames':10})[0]
        if S().get('room_name')!='room_tundra_town2':break
    snap(f'xr3_{mi}{d}')
    r=S().get('room_name')
    log('seg',mi,d,'room',r,'inbattle',S().get('in_battle'))
    if S().get('in_battle') in (1,'1',True):log('BATTLE');break
    if r!='room_tundra_town2':log('ROOM CHANGED',r);break
log('end',S().get('room_name'))
