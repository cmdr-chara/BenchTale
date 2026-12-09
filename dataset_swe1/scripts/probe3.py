import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
LOG=open('runs/devin_swe1/probe3.log','w',buffering=1)
def log(*a):print(*a,file=LOG,flush=True)
t0=time.time()
log('importing')
import stepper
log('imported',round(time.time()-t0,1))
from undertale_bench import UndertaleEnv
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=2,battle_step_frames=2)
log('env created',round(time.time()-t0,1))
env._attach()
log('attached pid',env._pid,round(time.time()-t0,1))
from undertale_bench import suspend as _susp
for _ in range(8):
    try:_susp.resume(env._pid)
    except Exception:pass
log('drained',round(time.time()-t0,1))
try:_susp.suspend(env._pid)
except Exception as e:log('susp err',e)
env._paused=True
log('paused',round(time.time()-t0,1))
st=env.ipc.wait_state(timeout=15)
log('got state',st['px'],st['py'],st['room_name'],round(time.time()-t0,1))
obs=env._obs(st)
log('obs built',round(time.time()-t0,1))
# one step
obs=env.step({'keys':{},'hold_frames':2})[0]
log('step1 done frame',obs['state']['frame'],round(time.time()-t0,1))
obs=env.step({'keys':{},'hold_frames':2})[0]
log('step2 done',round(time.time()-t0,1))
log('done')
