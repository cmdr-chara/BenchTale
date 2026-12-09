"""autonomous Greater Dog grinder: fight, die, recover, repeat until victory."""
import sys,time,ast,subprocess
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
def log(*a):
    print(*a,flush=True)
    with open('runs/devin_swe1/grind.log','a') as f:f.write(' '.join(str(x) for x in a)+'\n')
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
def act(name):
    global obs
    target={'check':(64,278),'beckon':(64,310),'ignore':(64,342),'pet':(324,278),'play':(324,310)}[name]
    if not nav_main(193):return False
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    ok=menu_nav(target)
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':12})[0]
    log('acted',name,ok)
    obs=env.step({'keys':{},'hold_frames':30})[0]
    return True
def survive_turn():
    """horizontal bounce dodge"""
    global obs
    hd=1
    for i in range(500):
        s=S()
        if s.get('in_battle') in (0,'0',False):return 'over'
        sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        bs=parse_blt(s.get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            keys={}
            # classify wave: horizontal spears spawn at right edge x>370 low y variance
            hspears=[b for b in bs if b[0]>340]
            jumpers=[b for b in bs if b[1]>330 and b[0]<340]
            threat=[b for b in bs if abs(b[0]-sx)<60 and abs(b[1]-sy)<30]
            if threat:
                ty=sum(b[1] for b in threat)/len(threat)
                keys['up' if sy>ty else 'down']=True
                if sy>366:keys={'up':True}
                if sy<272:keys={'down':True}
            elif jumpers:
                # horizontal continuous bounce to outrun aim
                if sx and sx>368:hd=-1
                if sx and sx<248:hd=1
                keys['right' if hd==1 else 'left']=True
                if sy<340:keys['down']=True
            else:
                # horizontal spear lanes: hug bottom far from y290 lane
                if sy<360:keys={'down':True}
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
    log('spare yellow?',yl)
    if yl:
        obs=env.press('z',6)
        obs=env.step({'keys':{},'hold_frames':15})[0]
        return 'spared'
    obs=env.press('x',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    return 'white'
def fight_battle():
    """one full battle. returns True if won"""
    global obs
    # advance intro
    for i in range(40):
        if S().get('soul_y')==446:break
        obs=env.press('z',4)
        obs=env.step({'keys':{},'hold_frames':10})[0]
    act('beckon')
    res=survive_turn()
    log('after beckon hp',res)
    seq=['pet','play','pet','pet','play','pet']
    for name in seq:
        if res=='over' or not isinstance(res,int) or res<=0:return False
        st=try_spare()
        if st=='spared':
            if S().get('in_battle') in (0,'0',False):
                log('BATTLE WON')
                return True
            res=survive_turn();continue
        act(name)
        res=survive_turn()
        log('after',name,'hp',res)
    return False
# main grind loop - current state should be in battle already
attempt=0
while attempt<8:
    attempt+=1
    log('=== attempt',attempt,'hp',S().get('hp'),'inbattle',S().get('in_battle'))
    if S().get('in_battle') in (1,'1',True):
        won=fight_battle()
        log('fight result won',won,'hp',S().get('hp'),'inbattle',S().get('in_battle'),'kills',S().get('kills'))
        snap('xgrind_end%d'%attempt)
        if won:
            log('VICTORY')
            break
    # recover only if actually dead/out of battle
    if S().get('in_battle') in (1,'1',True) and (S().get('hp') or 0)>0:
        log('battle still live at hp',S().get('hp'),'- continuing instead of recovering')
        attempt-=1
        continue
    log('recovering')
    try:
        r=subprocess.run([sys.executable,'-u','runs/devin_swe1/xrecover.py'],capture_output=True,text=True,timeout=600)
        log('recovery done')
    except Exception as e:
        log('recovery err',e)
    # reattach
    for _ in range(40):
        try:_susp.resume(env._pid)
        except Exception:pass
    env._paused=False
    try:
        st=env.ipc.wait_state(timeout=15)
        obs=env._obs(st)
    except Exception as e:
        log('reattach err',e)
log('GRIND END kills',S().get('kills'),'hp',S().get('hp'))
