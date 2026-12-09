"""measure soul speed + full wave capture in one sacrifice turn"""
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
# intro+beckon quick
for i in range(40):
    if S().get('soul_y')==446:break
    obs=env.press('z',4)
    obs=env.step({'keys':{},'hold_frames':10})[0]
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
nav_main(193)
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':10})[0]
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':10})[0]
menu_nav((64,310))
obs=env.press('z',6)
obs=env.step({'keys':{},'hold_frames':12})[0]
log('beckoned - measuring')
rec=[]
# hold UP the whole hell - measure soul displacement per step + record all bullets
for i in range(120):
    s=S()
    sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight');hp=s.get('hp')
    bs=parse_blt(s.get('blt'))
    inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
    if inhell:
        rec.append({'i':i,'soul':[sx,sy],'blt':bs,'hp':hp})
        obs=env.step({'keys':{'up':True},'hold_frames':2})[0]
        continue
    if mf==2 or sx==-400:
        obs=env.press('z',4)
        obs=env.step({'keys':{},'hold_frames':9})[0]
        continue
    if sy==446:
        log('back at menu iter',i,'hp',hp)
        break
    obs=env.step({'keys':{},'hold_frames':4})[0]
json.dump(rec,open('runs/devin_swe1/measure.json','w'))
log('recorded',len(rec),'hp end',S().get('hp'))
# soul speed estimate
if len(rec)>3:
    ys=[r['soul'][1] for r in rec[:8]]
    print('y series',ys)
    if len(ys)>2:print('up speed px/step',(ys[0]-ys[min(3,len(ys)-1)])/min(3,len(ys)-1))
