import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=4)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(n):Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
print('start room',S().get('room_name'))
# advance game over: passive waits + z presses, watch room changes
for i in range(30):
    r=S().get('room_name')
    if i%5==0:print(i,'room',r,'hp',S().get('hp'))
    if r!='room_gameover':
        print('LEFT gameover at iter',i,'-> room',r)
        snap('xgo_after')
        break
    obs=env.step({'keys':{},'hold_frames':30})[0]
    if i%3==2:obs=env.press('z',6)
print('end room',S().get('room_name'),'hp',S().get('hp'),'plot',S().get('plot'))
snap('xgo_end')
