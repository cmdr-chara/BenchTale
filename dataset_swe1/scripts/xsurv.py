"""precision wave survival with full bullet logging."""
import sys,time,ast
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
env._attach()
for _ in range(30):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
obs=env._obs(env.ipc.wait_state(timeout=10))
def S():return obs['state']
def parse_blt(b):
    if isinstance(b,list):return b
    try:
        v=ast.literal_eval(str(b))
        return v if isinstance(v,list) else []
    except Exception:return []
out=open('runs/devin_swe1/xsurv.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
blthist={}
firsthp=S().get('hp')
wf=open('runs/devin_swe1/xwave_dense.log','a')
for i in range(1100):
    sx,sy=S().get('soul_x'),S().get('soul_y')
    mf=S().get('myfight')
    if not S().get('in_battle'):log('battle over iter',i);break
    bs=parse_blt(S().get('blt'))
    inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
    if inhell:
        try:wf.write(str((i,sx,sy,S().get('hp'),[b for b in bs if 0<b[0]<700]))+chr(10));wf.flush()
        except Exception:pass
        live=[]
        for b in bs:
            if not (150<b[0]<500):continue
            key=round(b[1])
            prev=blthist.get(key)
            if prev is not None and abs(b[0]-prev)<1:
                blthist[key]=b[0]
                continue
            blthist[key]=b[0]
            live.append(b)
        threat=[b for b in live if 0<b[0]-sx<95 and b[1]>=340]
        keys={'up':True} if threat else {}
        obs=env.step({'keys':keys,'hold_frames':4})[0]
        if i%12==0:
            obs=env.press('z',3)
        continue
    if mf==2 or sx==-400:
        obs=env.press('z',4)
        time.sleep(0.25)
        obs=env.step({'keys':{},'hold_frames':3})[0]
        continue
    if sy==446:
        log('wave end hp',firsthp,'->',S().get('hp'),'iter',i)
        break
    obs=env.step({'keys':{},'hold_frames':4})[0]
log('done hp',S().get('hp'),'soul',S().get('soul_x'),S().get('soul_y'),'room',S().get('room_name'))
