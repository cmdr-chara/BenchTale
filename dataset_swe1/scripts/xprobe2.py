import sys,time,ast
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
from xsurv import survive_turn
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=6,battle_step_frames=2)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(n):
    Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
def log(*a):print(*a,flush=True)
def main_nav(xt):
    global obs
    for _ in range(8):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if sy!=446:return False
        if sx==xt:return True
        obs=env.press('right' if (sx or 0)<xt else 'left',5)
    return S().get('soul_x')==xt
def act_select(tx,ty):
    # open ACT from main, confirm enemy, navigate act grid, confirm, return True
    global obs
    if not main_nav(193):return False
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    obs=env.press('z',6)  # confirm enemy
    obs=env.step({'keys':{},'hold_frames':8})[0]
    for _ in range(12):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==(tx,ty):break
        if sx!=tx:obs=env.press('right' if (sx or 0)<tx else 'left',5)
        else:obs=env.press('down' if (sy or 0)<ty else 'up',5)
    ok=(S().get('soul_x'),S().get('soul_y'))==(tx,ty)
    if ok:
        obs=env.press('z',6)
        obs=env.step({'keys':{},'hold_frames':8})[0]
    return ok
def check_spare():
    global obs
    if not main_nav(508):return 'navfail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    on_spare=(S().get('soul_x'),S().get('soul_y'))==(64,278)
    log('spare yellow px',int(yellow),'onspare',on_spare)
    if yellow>15 and on_spare:
        obs=env.press('z',6)
        obs=env.step({'keys':{},'hold_frames':12})[0]
        return 'spared'
    obs=env.press('x',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    return 'white'
# step 1: finish current turn (post-check attack wave)
log('phase0 soul',S().get('soul_x'),S().get('soul_y'),'mf',S().get('myfight'))
r=survive_turn(env,obs,log)
log('survived check-turn hp',r)
# step 2: PET (64,310 per earlier? act grid: col1 x64 col2 x324, rows y278 y310. items order: Check(64,278) Beckon(324,278) Ignore(64,310) Pet(324,310) Play(64,342)? verify)
