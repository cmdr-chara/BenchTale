"""advance one battle turn: text+attack phase until back at main menu"""
import sys,time,ast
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
def bullets():
    b=S().get('blt')
    if not b:return []
    if isinstance(b,str):
        try:return ast.literal_eval(b)
        except Exception:return []
    return b if isinstance(b,list) else []
log=print
log('start soul',S().get('soul_x'),S().get('soul_y'),'mf',S().get('myfight'),'hp',S().get('hp'))
import re
def parse_blt(b):
    # blt like [[x,y],[x,y]]
    if isinstance(b,list):return b
    try:return ast.literal_eval(str(b))
    except Exception:return []
for i in range(250):
    s=S()
    sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight');hp=s.get('hp')
    if s.get('in_battle') in (0,'0',False):
        log('BATTLE OVER');break
    bs=parse_blt(s.get('blt'))
    inhell = bs and sx is not None and sx>-100 and sy is not None and 260<sy<420
    if inhell:
        # dodge: bullets in this fight travel horizontally (spears). find nearest threat x-window
        threat=[b for b in bs if abs(b[0]-sx)<80]
        keys={}
        if threat:
            tys=[b[1] for b in threat]
            # distance of closest threat in y
            dy=min(abs(t-sy) for t in tys)
            if dy<26:
                # move perpendicular: pick direction with more room, favor vertical
                ty=sum(tys)/len(tys)
                if sy<=ty:keys={'down':True} if sy<380 else {'up':True}
                else:keys={'up':True} if sy>270 else {'down':True}
        obs=env.step({'keys':keys,'hold_frames':2})[0]
        continue
    if mf==2 or sx==-400:
        obs=env.press('z',4)
        obs=env.step({'keys':{},'hold_frames':10})[0]
        continue
    if sy==446:
        log('MAIN MENU reached hp',hp,'iter',i)
        break
    obs=env.step({'keys':{},'hold_frames':5})[0]
log('end soul',S().get('soul_x'),S().get('soul_y'),'hp',S().get('hp'),'inbattle',S().get('in_battle'),'kills',S().get('kills'))
snap('xturn_end')
