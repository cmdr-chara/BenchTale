"""cross the danger bridge eastward; handle any cutscene."""
import sys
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
log('start',S().get('room_name'),'inbattle',S().get('in_battle'))
# move north-east toward bridge entry
for i in range(30):
    obs=env.step({'keys':{'right':True,'up':True},'hold_frames':8})[0]
    if i%10==9:
        log('ne',i,S().get('room_name'))
        if S().get('room_name')!='room_tundra_dangerbridge':break
snap('xbr_ne')
# now east across the bridge
prevroom=S().get('room_name')
samecount=0
for i in range(300):
    s=S();room=s.get('room_name')
    if room!=prevroom and room is not None:
        log('ROOM',prevroom,'->',room)
        snap('xbr_room')
        prevroom=room
    if s.get('inbattle') or s.get('in_battle') in (1,'1',True):
        log('BATTLE TRIGGERED')
        snap('xbr_battle')
        break
    keys={'right':True}
    obs=env.step({'keys':keys,'hold_frames':10})[0]
    if i%20==19:
        snap(f'xbr_p{i}')
        log('progress',i,room)
snap('xbr_end')
log('end',S().get('room_name'))
