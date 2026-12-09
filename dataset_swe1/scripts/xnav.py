"""navigate from lesserdog savepoint east to room_tundra_iceentrance"""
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
log('start',S().get('room_name'),S().get('px'),S().get('py'))
lastroom=S().get('room_name')
rooms=[lastroom]
stall=0
lastpos=(0,0)
for i in range(400):
    s=S()
    r=s.get('room_name');px,py=s.get('px'),s.get('py')
    if r=='room_tundra_iceentrance':
        log('REACHED iceentrance at',px,py)
        snap('xnav_ice')
        break
    if r!=lastroom:
        log('room',lastroom,'->',r,'at',px,py)
        rooms.append(r)
        snap('xnav_'+r[-12:])
        lastroom=r
    if s.get('in_battle') in (1,'1',True):
        log('BATTLE interrupted - aborting');snap('xnav_battle');break
    # move east; if stalled shift vertically
    obs=env.step({'keys':{'right':True},'hold_frames':8})[0]
    obs=env.step({'keys':{},'hold_frames':2})[0]
    np_=S().get('px'),S().get('py')
    if np_==(px,py):
        stall+=1
        # try vertical wiggle alternating
        d='down' if (stall//2)%2==0 else 'up'
        obs=env.step({'keys':{d:True},'hold_frames':8})[0]
        obs=env.step({'keys':{},'hold_frames':2})[0]
        if stall%6==5:
            log('stalled at',np_,'room',r);snap('xnav_stall')
        if stall>40:
            log('hard stuck at',np_,r);snap('xnav_stuck');break
    else:
        stall=0
    if i%30==0:log('at',np_,r)
log('end',S().get('room_name'),S().get('px'),S().get('py'),'rooms','>'.join(rooms))
