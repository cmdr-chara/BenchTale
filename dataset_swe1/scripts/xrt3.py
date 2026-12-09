import sys,ast,time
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
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(n):Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
def parse_blt(b):
    if isinstance(b,list):return b
    try:
        v=ast.literal_eval(str(b))
        return v if isinstance(v,list) else []
    except Exception:return []
def log(*a):print(*a,flush=True)
# try moving: jump and wiggle
for trial,keys in enumerate([{'up':True},{'left':True},{'right':True},{'up':True,'left':True}]):
    obs=env.step({'keys':keys,'hold_frames':15})[0]
    time.sleep(0.5)
    bs=parse_blt(S().get('blt'))
    log('move',trial,list(keys),'soul',S().get('soul_x'),S().get('soul_y'),'blt',len(bs),'mf',S().get('myfight'))
    snap(f'xmoves{trial}')
    if bs:log('BULLETS APPEARED');break
# check if soul even moves
obs=env.step({'keys':{'up':True},'hold_frames':20})[0]
log('after up20 soul',S().get('soul_x'),S().get('soul_y'))
obs=env.step({'keys':{'left':True},'hold_frames':20})[0]
log('after left20 soul',S().get('soul_x'),S().get('soul_y'))
