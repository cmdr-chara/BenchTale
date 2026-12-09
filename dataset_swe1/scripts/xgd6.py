"""Greater Dog v5 - correct sequence beckon>pet>play, oscillation dodging"""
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
def msgtail(n=170):return str(S().get('msg'))[-n:]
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
def act(name):
    global obs
    target={'check':(64,278),'beckon':(64,310),'ignore':(64,342),'pet':(324,278),'play':(324,310)}[name]
    if not nav_main(193):log('mainnav fail soul',S().get('soul_x'),S().get('soul_y'));return False
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    ok=menu_nav(target)
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':12})[0]
    log('acted',name,'navok',ok)
    obs=env.step({'keys':{},'hold_frames':40})[0]
    snap('xgd6_txt_'+name)
    log('TEXT:',msgtail())
    return True
osc=0
def survive_turn(tag):
    global obs,osc
    for i in range(500):
        s=S()
        if s.get('in_battle') in (0,'0',False):return 'over'
        sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        bs=parse_blt(s.get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            # continuous vertical oscillation - never hold still (bullets aim at soul)
            # top-hug: park near top edge, small jukes away from close bullets
            keys={'up':True} if sy>282 else {}
            close=[b for b in bs if abs(b[0]-sx)<70 and abs(b[1]-sy)<26]
            if close:
                ty=sum(b[1] for b in close)/len(close)
                keys={'down':True} if sy<ty+30 else {'up':True}
                if sy>360:keys={'up':True}
                if sy<272:keys={'down':True}
            # emergency: bullet imminently overlapping -> hard vertical juke
            close=[b for b in bs if abs(b[0]-sx)<40 and abs(b[1]-sy)<20]
            if close:
                ty=sum(b[1] for b in close)/len(close)
                keys={'up':True} if sy>ty else {'down':True}
                if sy>365:keys={'up':True}
                if sy<278:keys={'down':True}
            obs=env.step({'keys':keys,'hold_frames':2})[0]
            continue
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':9})[0]
            continue
        if sy==446:return S().get('hp')
        obs=env.step({'keys':{},'hold_frames':4})[0]
    return 'timeout'
def try_spare():
    global obs
    if not nav_main(508):return 'navfail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    yl=yellow>20
    log('spare yellow?',yl,int(yellow))
    if yl:
        obs=env.press('z',6)
        obs=env.step({'keys':{},'hold_frames':15})[0]
        return 'spared'
    obs=env.press('x',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    return 'white'
log('START hp',S().get('hp'))
# advance intro text until main menu
for i in range(40):
    s=S()
    if s.get('soul_y')==446:break
    if s.get('myfight')==2 or s.get('soul_x')==-400 or s.get('soul_x') in (64,):
        obs=env.press('z',4)
        obs=env.step({'keys':{},'hold_frames':10})[0]
    else:
        obs=env.step({'keys':{},'hold_frames':8})[0]
log('intro advanced, soul',S().get('soul_x'),S().get('soul_y'))
act('beckon')
res=survive_turn('bk')
log('hp after beckon',res)
seq=['pet','play','pet','pet','play','pet']
for ai,name in enumerate(seq):
    if res=='over' or not isinstance(res,int) or res<=0:break
    st=try_spare()
    if st=='spared':
        if S().get('in_battle') in (0,'0',False):log('WON');break
        res=survive_turn('sp');continue
    act(name)
    res=survive_turn('a%d'%ai)
    log('hp after',name,res)
log('END hp',S().get('hp'),'inbattle',S().get('in_battle'),'kills',S().get('kills'))
snap('xgd6_end')
