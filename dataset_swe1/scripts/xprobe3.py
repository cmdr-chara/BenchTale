"""definitive act prober: pet/play/ignore each with text capture, spare check after each."""
import sys,time,ast
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
from xsurv import survive_turn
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
def wait_main(maxi=200):
    """advance text/menus until cursor at main menu y446 or bullets."""
    global obs
    for i in range(maxi):
        s=S();sx,sy,mf=s.get('soul_x'),s.get('soul_y'),s.get('myfight')
        if sy==446:return True
        if sx is not None and sx>-100 and 255<(sy or 0)<430 and mf not in (2,'2'):return False  # bullets
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':9})[0]
        else:
            obs=env.step({'keys':{},'hold_frames':5})[0]
    return False
def menu_nav(tx,ty):
    global obs
    for _ in range(14):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==(tx,ty):return True
        if sx!=tx:obs=env.press('right' if (sx or 0)<tx else 'left',5)
        elif sy!=ty:obs=env.press('down' if (sy or 0)<ty else 'up',5)
    return (S().get('soul_x'),S().get('soul_y'))==(tx,ty)
def do_act(tx,ty,name):
    global obs
    if not menu_nav(193,446):log(name,'mainnav fail');return False
    obs=env.press('z',6)  # open ACT
    obs=env.step({'keys':{},'hold_frames':8})[0]
    obs=env.press('z',6)  # confirm enemy
    obs=env.step({'keys':{},'hold_frames':8})[0]
    ok=menu_nav(tx,ty)
    log(name,'nav',ok,S().get('soul_x'),S().get('soul_y'))
    if not ok:return False
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    snap(f'xp3_{name}')
    return True
def check_spare():
    global obs
    if not menu_nav(508,446):return 'navfail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    onspare=(S().get('soul_x'),S().get('soul_y'))==(64,278)
    log('spare yellowpx',int(yellow),'onspare',onspare)
    if yellow>10 and onspare:
        obs=env.press('z',6)
        obs=env.step({'keys':{},'hold_frames':14})[0]
        return 'spared'
    obs=env.press('x',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    return 'white'
acts=[(324,278,'pet'),(324,310,'play'),(64,342,'ignore'),(324,278,'pet2'),(64,342,'ignore2')]
for tx,ty,name in acts:
    s=S()
    if s.get('in_battle') in (0,'0',False):log('battle over');break
    # finish any pending state
    if s.get('soul_y')!=446:
        if s.get('soul_x')==-400 or s.get('myfight')==2:
            wait_main()
        r=None
        ss=S()
        if ss.get('soul_x') is not None and ss.get('soul_x')>-100 and 255<(ss.get('soul_y') or 0)<430:
            r=survive_turn(env,obs,log)
            log(name,'pre-survive',r)
            if r=='over':log('died');break
    # ensure main menu
    if S().get('soul_y')!=446:
        wait_main()
    if S().get('soul_y')!=446:
        log(name,'stuck not at menu, soul',S().get('soul_x'),S().get('soul_y'),'mf',S().get('myfight'))
        continue
    # spare check first
    cs=check_spare()
    log(name,'pre-sparecheck',cs)
    if cs=='spared':log('SPARED-VICTORY');break
    if S().get('soul_y')!=446:wait_main()
    do_act(tx,ty,name)
    # survive wave
    for _ in range(60):
        ss=S()
        if ss.get('soul_x') is not None and ss.get('soul_x')>-100 and 255<(ss.get('soul_y') or 0)<430:break
        if ss.get('soul_y')==446:break
        if ss.get('myfight')==2 or ss.get('soul_x')==-400:
            obs=env.press('z',4)
        obs=env.step({'keys':{},'hold_frames':4})[0]
    ss=S()
    if ss.get('soul_x') is not None and ss.get('soul_x')>-100 and 255<(ss.get('soul_y') or 0)<430:
        r=survive_turn(env,obs,log)
        log(name,'survive',r)
        if r=='over':log('died-or-won');break
log('end hp',S().get('hp'),'inbattle',S().get('in_battle'),'kills',S().get('kills'))
