"""probe spare status + test acts with full text reading. horizontal dodge survival."""
import sys,time,ast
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
def nav_main(xt):
    global obs
    for _ in range(8):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if sy!=446:return False
        if sx==xt:return True
        obs=env.press('right' if (sx or 0)<xt else 'left',5)
    return S().get('soul_x')==xt
def menu_nav(target):
    global obs
    for _ in range(12):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==target:return True
        if sx!=target[0]:obs=env.press('right' if (sx or 0)<target[0] else 'left',5)
        else:obs=env.press('down' if (sy or 0)<target[1] else 'up',5)
    return (S().get('soul_x'),S().get('soul_y'))==target
def survive_turn():
    global obs
    for i in range(500):
        s=S()
        if s.get('in_battle') in (0,'0',False):return 'over'
        sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        bs=parse_blt(s.get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            keys={}
            threat=[b for b in bs if abs(b[0]-sx)<34]
            if threat:
                tx=sum(b[0] for b in threat)/len(threat)
                keys['left' if sx>tx else 'right']=True
                if sx>375:keys={'left':True}
                if sx<245:keys={'right':True}
            elif bs:
                cx=sum(b[0] for b in bs)/len(bs)
                if sx>cx-40 and sx>250:keys={'left':True}
                elif sx<370:keys={'right':True}
            obs=env.step({'keys':keys,'hold_frames':2})[0]
            continue
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':9})[0]
            continue
        if sy==446:return S().get('hp')
        obs=env.step({'keys':{},'hold_frames':4})[0]
    return 'timeout'
log('start hp',S().get('hp'),'soul',S().get('soul_x'),S().get('soul_y'),'inbattle',S().get('in_battle'))
# finish any pending turn first
if S().get('soul_y')!=446 or S().get('myfight')==2:
    r=survive_turn()
    log('pre-survive',r)
# open mercy and CHECK visually + pixel
nav_main(508)
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':10})[0]
snap('xpa_mercy')
scr=np.array(obs['screen'])
region=scr[270:300,70:200]
yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
log('spare yellow px',int(yellow))
# cancel for now
obs=env.press('x',6)
obs=env.step({'keys':{},'hold_frames':8})[0]
