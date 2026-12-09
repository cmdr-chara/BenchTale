"""bullet pattern analyzer: survive one turn logging every bullet position per frame-step"""
import sys,time,ast,json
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
def parse_blt(b):
    if isinstance(b,list):return b
    try:
        v=ast.literal_eval(str(b))
        return v if isinstance(v,list) else []
    except Exception:return []
# wait for first bullet phase, recording everything, soul stays still at center-bottom
data=[]
started=False
for i in range(400):
    s=S()
    sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
    bs=parse_blt(s.get('blt'))
    if bs and sx and sx>-100:
        started=True
        data.append({'i':i,'soul':[sx,sy],'blt':bs,'frame':s.get('frame')})
        if i%6==0:snap('xan_%d'%(i//6))
        # passive - no movement (we want raw pattern data)
        obs=env.step({'keys':{},'hold_frames':2})[0]
        continue
    if started and not bs:
        log('bullet phase ended at iter',i)
        break
    if mf==2 or sx==-400:
        obs=env.press('z',4)
        obs=env.step({'keys':{},'hold_frames':8})[0]
        continue
    obs=env.step({'keys':{},'hold_frames':4})[0]
    if S().get('in_battle') in (0,'0',False):log('battle ended');break
json.dump(data,open('runs/devin_swe1/bullet_data.json','w'))
log('recorded',len(data),'frames hp',S().get('hp'),'inbattle',S().get('in_battle'))
snap('xan_end')
