import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=6,battle_step_frames=6)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def S():return obs['state']
# hold right for exactly 1 frame-step and read dbg DURING the hold
obs=env.step({'keys':{'right':True},'hold_frames':1})[0]
print('right-hold dbg_r',S().get('dbg_rcheck'),S().get('dbg_rdirect'),'dbg_z',S().get('dbg_zcheck'),S().get('dbg_zdirect'))
obs=env.step({'keys':{'z':True},'hold_frames':1})[0]
print('z-hold dbg_z',S().get('dbg_zcheck'),S().get('dbg_zdirect'),'dbg_r',S().get('dbg_rcheck'),S().get('dbg_rdirect'))
