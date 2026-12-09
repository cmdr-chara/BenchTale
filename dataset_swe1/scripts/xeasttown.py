"""return to town and systematically find the east exit at road level."""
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
log('start',S().get('room_name'))
# east back into town
for i in range(30):
    obs=env.step({'keys':{'right':True},'hold_frames':12})[0]
    if S().get('room_name')=='room_tundra_town':log('back in town');break
snap('xet_town')
# the road level: the gray road runs east-west through town center.
# player enters at west edge. walk east ALONG THE ROAD (no vertical drift) in short steps, snapping
for i in range(60):
    obs=env.step({'keys':{'right':True},'hold_frames':10})[0]
    if i%10==9:
        snap(f'xet{i}')
        log('east',i,S().get('room_name'))
    r=S().get('room_name')
    if r!='room_tundra_town':log('ROOM CHANGED',r);break
    if S().get('in_battle') in (1,'1',True):log('BATTLE');snap('xet_battle');break
log('end',S().get('room_name'))
