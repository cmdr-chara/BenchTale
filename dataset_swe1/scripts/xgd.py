"""Greater Dog full pacifist loop: pet + dodge + spare-check until battle over."""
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
def log(*a):print(*a,flush=True)
def parse_blt(b):
    if isinstance(b,list):return b
    try:return ast.literal_eval(str(b))
    except Exception:return []
def nav_main(x_target):
    global obs
    for _ in range(8):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if sy!=446 or sx==x_target:return sx==x_target
        obs=env.press('right' if (sx or 0)<x_target else 'left',6)
    return S().get('soul_x')==x_target
def menu_nav(target):
    global obs
    for _ in range(10):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==target:return True
        if sx!=target[0]:obs=env.press('right' if (sx or 0)<target[0] else 'left',5)
        elif sy!=target[1]:obs=env.press('down' if (sy or 0)<target[1] else 'up',5)
    return (S().get('soul_x'),S().get('soul_y'))==target
def act(name):
    global obs
    target={'check':(64,278),'beckon':(64,310),'ignore':(64,342),'pet':(324,278),'play':(324,310)}[name]
    if not nav_main(193):log('act nav fail main',S().get('soul_x'),S().get('soul_y'));return False
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    ok=menu_nav(target)
    log('act menu nav',ok,'soul',S().get('soul_x'),S().get('soul_y'))
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    log('acted',name)
    return True
def survive_turn():
    """text + bullets until main menu or battle end. returns hp"""
    global obs
    for i in range(250):
        s=S()
        sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        if s.get('in_battle') in (0,'0',False):return 'over'
        bs=parse_blt(s.get('blt'))
        inhell=bs and sx is not None and sx>-100 and sy is not None and 260<(sy or 0)<420
        if inhell:
            threat=[b for b in bs if abs(b[0]-sx)<80]
            keys={}
            if threat:
                tys=[b[1] for b in threat]
                dy=min(abs(t-sy) for t in tys)
                if dy<26:
                    ty=sum(tys)/len(tys)
                    if sy<=ty:keys={'down':True} if sy<380 else {'up':True}
                    else:keys={'up':True} if sy>270 else {'down':True}
            obs=env.step({'keys':keys,'hold_frames':2})[0]
            continue
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':10})[0]
            continue
        if sy==446:return S().get('hp')
        obs=env.step({'keys':{},'hold_frames':5})[0]
    return 'timeout'
def spare_status():
    """open mercy, scan spare color, return 'yellow'/'white'. leaves menu open."""
    global obs
    if not nav_main(508):return 'navfail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    scr=np.array(obs['screen'])
    # spare text region approx x70-200,y270-300 in 640x480
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    white=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]>200)).sum()
    log('spare px yellow',int(yellow),'white',int(white))
    return 'yellow' if yellow>20 else 'white'
log('START hp',S().get('hp'),'soul',S().get('soul_x'),S().get('soul_y'))
# cancel whatever menu is open
obs=env.press('x',6)
obs=env.step({'keys':{},'hold_frames':10})[0]
log('post-cancel soul',S().get('soul_x'),S().get('soul_y'))
acts=['pet','pet','pet','pet','play','pet']
for ai,name in enumerate(acts):
    s=S()
    if s.get('in_battle') in (0,'0',False):log('already over');break
    # first check spare each round after 1st act
    if ai>0:
        st=spare_status()
        if st=='yellow':
            obs=env.press('z',6)
            obs=env.step({'keys':{},'hold_frames':12})[0]
            log('SPARED inbattle',S().get('in_battle'),'hp',S().get('hp'))
            snap('xgd_spared')
            if S().get('in_battle') in (0,'0',False):break
            continue
        else:
            # cancel mercy menu
            obs=env.press('x',6)
            obs=env.step({'keys':{},'hold_frames':10})[0]
    act(name)
    snap('xgd_text%d'%ai)
    r=survive_turn()
    log('turn done hp',r,'kills',S().get('kills'))
    if r=='over':break
    if isinstance(r,int) and r<=0:log('DIED');break
log('END hp',S().get('hp'),'inbattle',S().get('in_battle'),'kills',S().get('kills'),'plot',S().get('plot'))
snap('xgd_end')
