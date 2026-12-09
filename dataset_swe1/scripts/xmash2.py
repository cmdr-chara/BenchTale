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
# mash z in real time with pauses, watching for change
for i in range(24):
    obs=env.press('z',3)
    time.sleep(0.9)
    obs=env.step({'keys':{},'hold_frames':4})[0]
    bs=parse_blt(S().get('blt'))
    if i%4==3:
        log('mash',i,'soul',S().get('soul_x'),S().get('soul_y'),'blt',len(bs),'mf',S().get('myfight'),'hp',S().get('hp'))
        snap(f'xmz{i}')
    if S().get('soul_y')==446:log('AT MENU');break
log('end soul',S().get('soul_x'),S().get('soul_y'))
