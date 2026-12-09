"""papyrus pacifist fighter: flirt every turn, jump-dodge waves, log everything, detect win/capture."""
import sys,ast,time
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
out=open('runs/devin_swe1/xpapfight.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def menu_nav(tx,ty):
    global obs
    for _ in range(14):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==(tx,ty):return True
        if sx is None or sy is None:return False
        if sx!=tx:obs=env.press('right' if sx<tx else 'left',5)
        elif sy!=ty:obs=env.press('down' if sy<ty else 'up',5)
    return (S().get('soul_x'),S().get('soul_y'))==(tx,ty)
def survive_wave(tag,maxit=800):
    global obs
    jumpcd=0
    firsthp=S().get('hp')
    for i in range(maxit):
        s=S();sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        if s.get('in_battle') in (0,'0',False):return 'over'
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
            obs=env.step({'keys':keys,'hold_frames':2})[0]
            continue
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':9})[0]
            continue
        if sy==446:
            log('wave',tag,'end hp',firsthp,'->',s.get('hp'))
            return s.get('hp')
        obs=env.step({'keys':{},'hold_frames':4})[0]
    return 'timeout'
def to_menu():
    global obs
    for _ in range(80):
        s=S();sx,sy,mf=s.get('soul_x'),s.get('soul_y'),s.get('myfight')
        if sy==446:return True
        if sx is not None and sx>-100 and 255<(sy or 0)<430 and mf not in (2,'2'):return False
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':8})[0]
        else:
            obs=env.step({'keys':{},'hold_frames':5})[0]
    return S().get('soul_y')==446
def do_flirt(turn):
    global obs
    if S().get('soul_y')!=446:
        if not to_menu():
            r=survive_wave('pre')
            if r=='over':return 'over'
    if S().get('soul_y')!=446:to_menu()
    if S().get('soul_y')!=446:return 'fail'
    if not menu_nav(193,446):return 'fail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    if not menu_nav(324,278):return 'fail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':12})[0]
    snap(f'xpf_flirt{turn}')
    return 'done'
def check_spare(tag):
    global obs
    if S().get('soul_y')!=446:to_menu()
    if not menu_nav(508,446):return 'navfail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    onspare=(S().get('soul_x'),S().get('soul_y'))==(64,278)
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    log('sparecheck',tag,'yellow',int(yellow),'onspare',onspare)
    snap(f'xpf_spare{tag}')
    if yellow>10 and onspare:
        obs=env.press('z',6)
        obs=env.step({'keys':{},'hold_frames':16})[0]
        return 'spared'
    obs=env.press('x',6)
    obs=env.step({'keys':{},'hold_frames':6})[0]
    return 'white'
log('papyrus fight start hp',S().get('hp'),'inbattle',S().get('in_battle'))
# advance intro text first
for _ in range(4):
    obs=env.press('z',4)
    obs=env.step({'keys':{},'hold_frames':9})[0]
for turn in range(1,14):
    if S().get('in_battle') in (0,'0',False):log('BATTLE ENDED turn',turn);break
    cs=check_spare(turn)
    if cs=='spared':
        log('SPARE-ATTEMPTED turn',turn)
        # continue advancing - might be the win
        for _ in range(6):
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':9})[0]
        if S().get('in_battle') in (0,'0',False):log('VICTORY');break
    r=do_flirt(turn)
    log('flirt',turn,r)
    if r=='over':break
    rw=survive_wave(f'f{turn}')
    log('flirtwave',turn,rw)
    if rw=='over':
        log('battle ended mid-wave hp',S().get('hp'),'inbattle',S().get('in_battle'),'room',S().get('room_name'))
        break
log('end hp',S().get('hp'),'inbattle',S().get('in_battle'),'kills',S().get('kills'),'room',S().get('room_name'))
