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
# passive wait 8 real seconds
for i in range(8):
    time.sleep(1)
    obs=env.step({'keys':{},'hold_frames':5})[0]
    bs=parse_blt(S().get('blt'))
    log('wait',i,'blt',len(bs),'soul',S().get('soul_x'),S().get('soul_y'),'hp',S().get('hp'))
    if bs:log('BULLETS');break
# if still stuck try x then z
bs=parse_blt(S().get('blt'))
if not bs:
    for k in ['x','z','enter','z','z']:
        try:obs=env.press(k,5)
        except Exception as e:log('keyerr',k,e)
        time.sleep(0.8)
        obs=env.step({'keys':{},'hold_frames':5})[0]
        bs=parse_blt(S().get('blt'))
        log('key',k,'blt',len(bs),'soul',S().get('soul_x'),S().get('soul_y'),'mf',S().get('myfight'))
        snap(f'xrt2_{k}')
        if bs:break
