"""full recovery chain: gameover -> nav -> solve -> east -> trigger battle. stops when inbattle."""
import sys,time,subprocess,os
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=5,battle_step_frames=3)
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
# 1. gameover advance
if S().get('room_name')=='room_gameover':
    log('in gameover - advancing')
    for i in range(30):
        if S().get('room_name')!='room_gameover':break
        obs=env.step({'keys':{},'hold_frames':30})[0]
        if i%3==2:obs=env.press('z',6)
    log('now',S().get('room_name'))
env.close()
# 2. nav east (xnav) then solve (xwin) then east trigger (xeast3+xgd_trigger) as subprocesses
for script in ['xnav.py','xwin.py','xeast3.py','xgd_trigger.py']:
    log('running',script)
    r=subprocess.run([sys.executable,'-u','runs/devin_swe1/'+script],capture_output=True,text=True,timeout=400,cwd='/c/Users/Administrator/repos/undertale-bench' if os.name!='nt' else None)
    tail=(r.stdout or '')[-200:]
    log(script,'done',tail.replace('\n',' | '))
    if script=='xwin.py':
        pass
log('recovery chain complete')
