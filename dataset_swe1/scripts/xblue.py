"""blue-soul mode survivor: gravity - soul rests at bottom; jump (up) over approaching bones.
also advances speech/text with z when needed. logs bullet data."""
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
out=open('runs/devin_swe1/xblue.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def survive_blue(maxit=900):
    global obs
    jumpcd=0
    for i in range(maxit):
        s=S();sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        if s.get('in_battle') in (0,'0',False):return 'over'
        bs=parse_blt(s.get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            if i%10==0:log('B',i,'soul',sx,sy,'hp',s.get('hp'),'blt',[(round(b[0]),round(b[1])) for b in bs[:4]],'n',len(bs))
            keys={}
            # jump if a bullet is approaching near soul x and low (ground level)
            threat=[b for b in bs if abs(b[0]-sx)<45 and b[1]>330]
            if threat and sy>355 and jumpcd<=0:
                keys['up']=True
                jumpcd=6
            elif jumpcd>0:
                if jumpcd>3:keys['up']=True  # hold for height
                jumpcd-=1
            obs=env.step({'keys':keys,'hold_frames':2})[0]
            continue
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':8})[0]
            continue
        if sy==446:return s.get('hp')
        obs=env.step({'keys':{},'hold_frames':4})[0]
    return 'timeout'
r=survive_blue()
log('survive result',r,'hp',S().get('hp'))
