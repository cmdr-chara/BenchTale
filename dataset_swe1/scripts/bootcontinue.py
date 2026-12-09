import sys,time
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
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
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def S():return obs['state']
def snap(n):
    Image.fromarray(np.array(obs['screen'])).convert('RGB').save('runs/devin_swe1/'+n+'.png')
def log(*a):print(*a,flush=True)
log('start',S().get('room_name'),S().get('plot'),S().get('hp'))
for i in range(18):
    r0=S().get('room_name')
    obs=env.press('z',6)
    time.sleep(0.15)
    obs=env.step({'keys':{},'hold_frames':20})[0]
    r=S().get('room_name')
    log('z',i,r0,'->',r,'plot',S().get('plot'),'hp',S().get('hp'),'pos',S().get('px'),S().get('py'))
    if i in (0,1,2,3,5,8):snap('bootcont_%d'%i)
    if r not in ('room_introstory','room_introimage','room_intromenu'):
        # loaded or entered gameplay; stop pressing to avoid side effects
        log('gameplay reached',r,'plot',S().get('plot'),'hp',S().get('hp'),'pos',S().get('px'),S().get('py'))
        snap('bootcont_loaded')
        break
log('final',S().get('room_name'),S().get('plot'),S().get('hp'),S().get('px'),S().get('py'),S().get('items_csv'))
