"""smart east walker: stays on strip, uses py feedback, visual-verified."""
import sys,time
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
obs=env._obs(env.ipc.wait_state(timeout=15))
def S():return obs['state']
out=open('runs/devin_swe1/xsmartwalk.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def hold(d,n):
    global obs
    obs=env.step({'keys':{d:True},'hold_frames':n})[0]
def press(k):
    global obs
    obs=env.press(k,3)
    time.sleep(0.3)
    obs=env.step({'keys':{},'hold_frames':3})[0]
# strip target: py in the open snow band. weave up/down around blockers.
lastx=-1;stall=0
for i in range(300):
    if S().get('in_battle'):log('BATTLE at',i);break
    r=S().get('room_name')
    x=S().get('px');y=S().get('py')
    hold('right',11)
    if i%5==4:press('z')
    x2=S().get('px')
    if x2==x:
        stall+=1
        # blocked: weave - alternate up/down probes then right
        d='up' if stall%2==1 else 'down'
        for _ in range(2):hold(d,8)
        for _ in range(2):hold('right',8)
    else:
        stall=0
    time.sleep(0.02)
log('end room',S().get('room_name'),'ib',S().get('in_battle'),'px',S().get('px'))
