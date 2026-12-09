"""walk east from puzzle end until Greater Dog battle triggers"""
import sys,time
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
log('start',S().get('room_name'),S().get('px'),S().get('py'),'hp',S().get('hp'))
lastroom=S().get('room_name')
stall=0
shift=0
for i in range(500):
    s=S()
    r=s.get('room_name');px,py=s.get('px'),s.get('py')
    if s.get('in_battle') in (1,'1',True):
        log('BATTLE at',px,py,r,'hp',s.get('hp'))
        snap('xe3_battle')
        break
    if r!=lastroom:
        log('room',lastroom,'->',r)
        snap('xe3_'+r[-10:])
        lastroom=r
    obs=env.step({'keys':{'right':True},'hold_frames':9})[0]
    obs=env.step({'keys':{},'hold_frames':2})[0]
    np_=S().get('px'),S().get('py')
    if np_==(px,py):
        stall+=1
        d=['down','up'][shift%2]
        obs=env.step({'keys':{d:True},'hold_frames':7})[0]
        obs=env.step({'keys':{},'hold_frames':2})[0]
        shift+=1
        if stall>25:
            log('hard stuck',np_,r);snap('xe3_stuck');break
    else:
        stall=0
    if i%40==0:log('at',np_,r)
log('end',S().get('room_name'),S().get('px'),S().get('py'),'inbattle',S().get('in_battle'),'hp',S().get('hp'))
