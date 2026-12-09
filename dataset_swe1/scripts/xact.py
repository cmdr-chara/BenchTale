"""perform one ACT: args = act name. assumes main menu active."""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=4,battle_step_frames=2)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(n):Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
name=sys.argv[1] if len(sys.argv)>1 else 'pet'
log=print
target={'check':(64,278),'beckon':(64,310),'ignore':(64,342),'pet':(324,278),'play':(324,310)}[name]
log('start soul',S().get('soul_x'),S().get('soul_y'))
# navigate main menu to ACT(193)
for _ in range(8):
    sx,sy=S().get('soul_x'),S().get('soul_y')
    if sy!=446:break
    if sx==193:break
    if sx<193:obs=env.press('right',6)
    else:obs=env.press('left',6)
log('at main',S().get('soul_x'),S().get('soul_y'))
obs=env.press('z',6)  # open ACT enemy select
obs=env.step({'keys':{},'hold_frames':10})[0]
log('enemy sel soul',S().get('soul_x'),S().get('soul_y'))
obs=env.press('z',6)  # confirm enemy -> act list
obs=env.step({'keys':{},'hold_frames':10})[0]
log('actlist soul',S().get('soul_x'),S().get('soul_y'))
snap('xact_list')
# navigate to target
for _ in range(10):
    sx,sy=S().get('soul_x'),S().get('soul_y')
    if (sx,sy)==target:break
    if sx!=target[0]:
        obs=env.press('right' if sx<target[0] else 'left',6)
    elif sy!=target[1]:
        obs=env.press('down' if sy<target[1] else 'up',6)
log('pre-act soul',S().get('soul_x'),S().get('soul_y'),'target',target)
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':8})[0]
log('acted',name,'soul',S().get('soul_x'),S().get('soul_y'),'mf',S().get('myfight'))
snap('xact_result')
