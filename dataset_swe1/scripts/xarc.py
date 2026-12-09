"""measure jump arc: hold up for varying iters, record sy trajectory."""
import sys,time,ast
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
env._attach()
for _ in range(30):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
obs=env._obs(env.ipc.wait_state(timeout=10))
def S():return obs['state']
out=open('runs/devin_swe1/xarc.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
# wait until in-wave (inhell)
def inhell():
    sx,sy=S().get('soul_x'),S().get('soul_y')
    mf=S().get('myfight')
    return sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
log('waiting for wave')
for _ in range(300):
    if inhell():break
    obs=env.step({'keys':{},'hold_frames':4})[0]
log('in wave - measuring arcs')
# measure: wait until grounded (sy>=368), then hold up K iters, record sy each iter for 30 iters
for holdk in (2,4,6,10):
    # wait for grounded
    for _ in range(40):
        sy=S().get('soul_y')
        if sy and sy>=367:break
        obs=env.step({'keys':{},'hold_frames':4})[0]
    traj=[]
    # press up for holdk iters
    for k in range(holdk):
        obs=env.step({'keys':{'up':True},'hold_frames':4})[0]
        traj.append(round(S().get('soul_y') or -1,1))
    # release, keep recording
    for k in range(26-holdk):
        obs=env.step({'keys':{},'hold_frames':4})[0]
        traj.append(round(S().get('soul_y') or -1,1))
        if not S().get('in_battle'):break
    log('hold',holdk,'traj',traj,'hp',S().get('hp'))
    if not S().get('in_battle'):break
log('done hp',S().get('hp'))
