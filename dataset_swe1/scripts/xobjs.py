import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
env=UndertaleEnv(mode='lite',obs_screen=False,step_frames=6,battle_step_frames=2)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
s=obs['state']
print('keys',sorted(s.keys()))
for k in ['objs','objects','exits','doors','room_name','x','y','plot','flags_csv']:
    v=s.get(k)
    print(k,':',str(v)[:400])
