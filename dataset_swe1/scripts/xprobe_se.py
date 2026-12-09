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
log('start',S().get('px'),S().get('py'),S().get('room_name'))
# push south as far as possible
for i in range(15):
    p0=S().get('px'),S().get('py')
    obs=env.step({'keys':{'down':True},'hold_frames':8})[0]
    obs=env.step({'keys':{},'hold_frames':2})[0]
    p=S().get('px'),S().get('py')
    if p==p0:break
    if S().get('in_battle') in (1,'1',True):log('BATTLE');break
log('south end',S().get('px'),S().get('py'))
snap('xse_south')
# now east
for i in range(30):
    p0=S().get('px'),S().get('py')
    obs=env.step({'keys':{'right':True},'hold_frames':8})[0]
    obs=env.step({'keys':{},'hold_frames':2})[0]
    p=S().get('px'),S().get('py')
    if S().get('in_battle') in (1,'1',True):
        log('BATTLE at',p);snap('xse_battle');break
    if S().get('room_name')!='room_tundra_poffzone':
        log('room change',S().get('room_name'),p);snap('xse_room');break
    if p==p0 and i>3:
        log('east stuck at',p);break
    if i%8==0:log('east at',p)
log('end',S().get('px'),S().get('py'),S().get('room_name'),'inbattle',S().get('in_battle'))
snap('xse_end')
