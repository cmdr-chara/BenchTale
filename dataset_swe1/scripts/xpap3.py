"""papyrus round 3: real-time throughout, item survival, patient waves, z-mash bubbles, observe acts."""
import sys,ast,time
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
def parse_blt(b):
    if isinstance(b,list):return b
    try:
        v=ast.literal_eval(str(b))
        return v if isinstance(v,list) else []
    except Exception:return []
out=open('runs/devin_swe1/xpap3.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
# phase 1: walk east until battle
for i in range(90):
    obs=env.step({'keys':{'right':True},'hold_frames':11})[0]
    if i%4==3:obs=env.press('z',3)
    if S().get('in_battle') in (1,'1',True):
        log('BATTLE TRIGGERED step',i)
        break
    if S().get('room_name') not in ('room_fogroom',):
        log('room changed',S().get('room_name'))
        break
    time.sleep(0.05)
log('phase1 end inbattle',S().get('in_battle'),'room',S().get('room_name'))
snap('xp3_trigger')
