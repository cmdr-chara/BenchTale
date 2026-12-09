"""advance speech then observe wave passively (blue attack test: stand still)."""
import sys,ast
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
def parse_blt(b):
    if isinstance(b,list):return b
    try:
        v=ast.literal_eval(str(b))
        return v if isinstance(v,list) else []
    except Exception:return []
def log(*a):print(*a,flush=True)
# advance speech with z presses until bullets appear or menu
for i in range(10):
    obs=env.press('z',4)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    bs=parse_blt(S().get('blt'))
    log('adv',i,'soul',S().get('soul_x'),S().get('soul_y'),'blt n',len(bs),'mf',S().get('myfight'))
    if bs:break
# passive observation - stand still
for i in range(250):
    s=S();sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
    bs=parse_blt(s.get('blt'))
    if s.get('in_battle') in (0,'0',False):log('battle over');break
    if sy==446:log('BACK AT MENU hp',s.get('hp'));break
    if i%10==0:log('obs',i,'soul',sx,sy,'hp',s.get('hp'),'blt',[(round(b[0]),round(b[1])) for b in bs[:4]])
    if mf==2 or sx==-400:
        obs=env.press('z',4)
        obs=env.step({'keys':{},'hold_frames':7})[0]
        continue
    obs=env.step({'keys':{},'hold_frames':2})[0]
log('end hp',S().get('hp'))
