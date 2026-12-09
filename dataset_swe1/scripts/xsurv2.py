"""enhanced wave survival: jump-dodge + periodic z mashes to clear monologue bubbles."""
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
out=open('runs/devin_swe1/xsurv2.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
jumpcd=0
zcounter=0
for i in range(500):
    s=S();sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
    if s.get('in_battle') in (0,'0',False):log('battle over room',s.get('room_name'));break
    bs=parse_blt(s.get('blt'))
    inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
    if inhell:
        keys={}
        threat=[b for b in bs if abs(b[0]-sx)<48 and b[1]>325]
        if threat and (sy or 0)>352 and jumpcd<=0:
            keys['up']=True;jumpcd=7
        elif jumpcd>0:
            if jumpcd>3:keys['up']=True
            jumpcd-=1
        obs=env.step({'keys':keys,'hold_frames':4})[0]
        # occasional z-mash to clear monologues (no bullets moving = probably talking)
        zcounter+=1
        if zcounter%25==0 and len(bs)==0:
            obs=env.press('z',3)
        if i%60==0:log('hell',i,'soul',sx,sy,'hp',s.get('hp'),'n',len(bs))
        continue
    if mf==2 or sx==-400:
        obs=env.press('z',4)
        obs=env.step({'keys':{},'hold_frames':8})[0]
        continue
    if sy==446:
        log('AT MENU hp',s.get('hp'))
        break
    obs=env.step({'keys':{},'hold_frames':5})[0]
log('end hp',S().get('hp'),'inbattle',S().get('in_battle'))
