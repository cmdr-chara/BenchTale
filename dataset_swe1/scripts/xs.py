import sys,ast
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from xsurv import survive_turn
env=UndertaleEnv(mode='lite',obs_screen=False,step_frames=6,battle_step_frames=2)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def log(*a):print(*a,flush=True)
r=survive_turn(env,obs,log)
log('survived hp',r,'soul',obs['state'].get('soul_x'),obs['state'].get('soul_y'),'inbattle',obs['state'].get('in_battle'))
