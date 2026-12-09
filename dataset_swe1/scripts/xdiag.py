import sys,json
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=2,battle_step_frames=2)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
print('state keys:',list(obs['state'].keys()))
print('px' in obs['state'], 'player_x' in obs['state'])
for k in obs['state']:
    v=obs['state'][k]
    if not isinstance(v,(list,dict)):print(k,'=',v)
