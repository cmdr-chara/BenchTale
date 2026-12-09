import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=6,battle_step_frames=2)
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
def menu_nav(tx,ty):
    global obs
    for _ in range(14):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==(tx,ty):return True
        if sx!=tx:obs=env.press('right' if (sx or 0)<tx else 'left',5)
        elif sy!=ty:obs=env.press('down' if (sy or 0)<ty else 'up',5)
    return (S().get('soul_x'),S().get('soul_y'))==(tx,ty)
# currently at main menu cursor 193 (ACT). open act
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':8})[0]
log('enemyselect soul',S().get('soul_x'),S().get('soul_y'))
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':8})[0]
log('actlist soul',S().get('soul_x'),S().get('soul_y'))
snap('xig_actlist')
# navigate candidate Ignore at (64,310)
ok=menu_nav(64,310)
log('nav to 64,310',ok,'soul',S().get('soul_x'),S().get('soul_y'))
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':10})[0]
log('after z mf',S().get('myfight'),'soul',S().get('soul_x'),S().get('soul_y'))
snap('xig_text')
