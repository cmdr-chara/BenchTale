"""Greater Dog pacifist v2: velocity-aware dodging, beckon->pets->spare."""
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
    for _ in range(10):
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
    obs=env.step({'keys':{},'hold_frames':8})[0]
    log('acted',name,'nav',ok)
    return True
prev_blt={}
def dodge():
    """velocity-aware dodge, one step. returns True if bullets active"""
    global obs,prev_blt
    s=S()
    bs=parse_blt(s.get('blt'))
    sx,sy=s.get('soul_x'),s.get('soul_y')
    if not bs or sx is None or sx<-100 or sy is None or not(255<sy<430):
        prev_blt={}
        return False
    # compute velocity by matching nearest bullet positions
    threats=[]
    used=set()
    for b in bs:
        bx,by=b[0],b[1]
        vx=vy=0
        best=None;bd=25**2
        for pid,(px,py) in prev_blt.items():
            d=(px-bx)**2+(py-by)**2
            if d<bd:bd=d;best=(px,py)
        if best:vx,vy=bx-best[0],by-best[1]
        threats.append((bx,by,vx,vy))
    prev_blt={i:(b[0],b[1]) for i,b in enumerate(bs)}
    # predict: any bullet whose path crosses near soul within ~40 frames?
    danger=[]
    for bx,by,vx,vy in threats:
        for t in range(0,40,4):
            fx,fy=bx+vx*t,by+vy*t
            if abs(fx-sx)<14 and abs(fy-sy)<16:
                danger.append((bx,by,vx,vy,t));break
    keys={}
    if danger:
        # move perpendicular to average threat velocity, direction with more room
        avy=sum(d[3] for d in danger)/len(danger)
        avx=sum(d[2] for d in danger)/len(danger)
        if abs(avx)>=abs(avy):
            # horizontal bullets: dodge vertically, away from bullet ys
            dys=[d[1] for d in danger]
            ty=sum(dys)/len(dys)
            if sy<ty:keys={'down':True} if sy<370 else {'up':True}
            else:keys={'up':True} if sy>275 else {'down':True}
        else:
            dxs=[d[0] for d in danger]
            tx=sum(dxs)/len(dxs)
            if sx<tx:keys={'right':True} if sx<370 else {'left':True}
            else:keys={'left':True} if sx>240 else {'right':True}
    else:
        # no danger: drift to bottom-center safe zone
        if sy<365:keys={'down':True}
    obs=env.step({'keys':keys,'hold_frames':2})[0]
    return True
def survive_turn():
    global obs,prev_blt
    prev_blt={}
    for i in range(400):
        s=S()
        if s.get('in_battle') in (0,'0',False):return 'over'
        sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        bs=parse_blt(s.get('blt'))
        inhell=bs and sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430
        if inhell:
            dodge();continue
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':10})[0]
            continue
        if sy==446:return S().get('hp')
        # transition - small passive wait
        obs=env.step({'keys':{},'hold_frames':4})[0]
    return 'timeout'
def spare_yellow():
    global obs
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    return yellow>20
def try_spare():
    global obs
    if not nav_main(508):return 'navfail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    yl=spare_yellow()
    log('spare yellow?',yl)
    if yl:
        obs=env.press('z',6)
        obs=env.step({'keys':{},'hold_frames':15})[0]
        return 'spared'
    obs=env.press('x',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    return 'white'
log('START hp',S().get('hp'))
seq=['beckon','pet','pet','pet','pet','pet']
r=try_spare if False else None
# first turn: beckon
act('beckon')
res=survive_turn()
log('after beckon turn hp',res)
for i in range(6):
    if res=='over':break
    if not isinstance(res,int) or res<=0:break
    st=try_spare()
    if st=='spared':
        if S().get('in_battle') in (0,'0',False):
            log('BATTLE WON');break
        res=survive_turn();continue
    act('pet')
    snap('xgd2_text%d'%i)
    res=survive_turn()
    log('after pet',i,'hp',res)
log('END hp',S().get('hp'),'inbattle',S().get('in_battle'),'kills',S().get('kills'))
snap('xgd2_end')
