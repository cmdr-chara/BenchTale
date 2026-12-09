"""record one full attack wave: bullet positions + soul + hp every step. passive (no dodge input)."""
import sys,ast,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=6,battle_step_frames=1)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def S():return obs['state']
def parse_blt(b):
    if isinstance(b,list):return b
    try:
        v=ast.literal_eval(str(b))
        return v if isinstance(v,list) else []
    except Exception:return []
out=open('runs/devin_swe1/wavelog.txt','w')
def log(*a):
    print(*a,flush=True);out.write(' '.join(str(x) for x in a)+'\n');out.flush()
log('wrec start')
for i in range(1400):
    s=S();sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
    bs=parse_blt(s.get('blt'))
    inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
    if inhell:
        log('W',i,'soul',sx,sy,'hp',s.get('hp'),'blt',[(round(b[0]),round(b[1])) for b in bs[:6]],'n',len(bs))
        if i%12==0:
            Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/wv{i}.png')
        obs=env.step({'keys':{},'hold_frames':2})[0]
        continue
    if mf==2 or sx==-400:
        obs=env.press('z',4);obs=env.step({'keys':{},'hold_frames':6})[0];continue
    if sy==446:
        log('WEND at menu hp',s.get('hp'))
        break
    obs=env.step({'keys':{},'hold_frames':4})[0]
log('recorder done')
