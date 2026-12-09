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
# go back south/west into town1 first
for _ in range(15):
    obs=env.step({'keys':{'down':True},'hold_frames':10})[0]
r=S().get('room_name')
log('after south',r)
snap('xr6_back')
# probe east at current level with vertical weaving
for i in range(24):
    for _ in range(8):
        obs=env.step({'keys':{'right':True},'hold_frames':10})[0]
        if S().get('room_name')!=r:break
    r2=S().get('room_name')
    if r2!=r:log('ROOM CHANGED',r2);snap('xr6_newroom');break
    vd='up' if i%2==0 else 'down'
    for _ in range(3):obs=env.step({'keys':{vd:True},'hold_frames':8})[0]
    if i%4==3:snap(f'xr6_{i}')
    log('probe',i,S().get('room_name'),'inbattle',S().get('in_battle'))
    if S().get('in_battle') in (1,'1',True):log('BATTLE');break
log('end',S().get('room_name'))
