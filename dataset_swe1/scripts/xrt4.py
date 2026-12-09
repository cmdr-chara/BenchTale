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
def log(*a):print(*a,flush=True)
# rapid z mash x15
for i in range(15):
    obs=env.press('z',2)
    time.sleep(0.15)
bs=parse_blt(S().get('blt'))
log('after mash blt',len(bs),'soul',S().get('soul_x'),S().get('soul_y'),'mf',S().get('myfight'))
snap('xmash')
# long hold z
obs=env.step({'keys':{'z':True},'hold_frames':40})[0]
bs=parse_blt(S().get('blt'))
log('after zhold blt',len(bs),'soul',S().get('soul_x'),S().get('soul_y'))
snap('xzhold')
