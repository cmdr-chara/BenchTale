import sys,time,ast
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=6,battle_step_frames=2)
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
# cancel any open submenu
obs=env.press('x',6)
obs=env.step({'keys':{},'hold_frames':10})[0]
log('post-cancel soul',S().get('soul_x'),S().get('soul_y'))
# navigate to MERCY verifying each press
for i in range(10):
    sx,sy=S().get('soul_x'),S().get('soul_y')
    log('nav',i,sx,sy)
    if sy!=446:break
    if sx==508:break
    obs=env.press('right' if (sx or 0)<508 else 'left',5)
sx,sy=S().get('soul_x'),S().get('soul_y')
log('final nav',sx,sy)
if sx==508 and sy==446:
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    log('mercy soul',S().get('soul_x'),S().get('soul_y'))
    snap('xm2_mercy')
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    log('yellow px',int(yellow))
