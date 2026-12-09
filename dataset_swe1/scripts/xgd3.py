"""Greater Dog v3 - lite mode precision + full text logging"""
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
def msgtail(n=200):return str(S().get('msg'))[-n:]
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
    if not nav_main(193):log('mainnav fail');return False
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    snap('xgd3_actlist')
    ok=menu_nav(target)
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    log('acted',name,'ok',ok)
    # let text type fully then log it
    obs=env.step({'keys':{},'hold_frames':40})[0]
    snap('xgd3_txt_'+name)
    log('TEXT:',msgtail(160))
    return True
prev={}
def dodge():
    global obs,prev
    s=S()
    bs=parse_blt(s.get('blt'))
    sx,sy=s.get('soul_x'),s.get('soul_y')
    if not bs or sx is None or sx<-100 or sy is None or not(255<sy<430):
        prev={};return False
    threats=[]
    for b in bs:
        bx,by=b[0],b[1]
        vx=vy=0
        best=None;bd=30**2
        for px,py in prev.values():
            d=(px-bx)**2+(py-by)**2
            if d<bd:bd=d;best=(px,py)
        if best:vx,vy=bx-best[0],by-best[1]
        threats.append((bx,by,vx,vy))
    prev={i:(b[0],b[1]) for i,b in enumerate(bs)}
    danger=[]
    for bx,by,vx,vy in threats:
        for t in range(0,44,3):
            fx,fy=bx+vx*t,by+vy*t
            if abs(fx-sx)<15 and abs(fy-sy)<17:
                danger.append((bx,by,vx,vy));break
    keys={}
    if danger:
        dys=[d[1] for d in danger];ty=sum(dys)/len(dys)
        dxs=[d[0] for d in danger];tx=sum(dxs)/len(dxs)
        vxs=[abs(d[2]) for d in danger];vys=[abs(d[3]) for d in danger]
        if sum(vxs)>=sum(vys):
            if sy<ty:keys={'down':True} if sy<368 else {'up':True}
            else:keys={'up':True} if sy>275 else {'down':True}
        else:
            if sx<tx:keys={'right':True} if sx<370 else {'left':True}
            else:keys={'left':True} if sx>240 else {'right':True}
    else:
        if sy<360:keys={'down':True}
    obs=env.step({'keys':keys,'hold_frames':2})[0]
    return True
def survive_turn(tag):
    global obs,prev
    prev={}
    hits0=S().get('hp')
    for i in range(500):
        s=S()
        if s.get('in_battle') in (0,'0',False):return 'over'
        sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        bs=parse_blt(s.get('blt'))
        inhell=bs and sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430
        if inhell:
            if i%40==0:snap('xgd3_hell_'+tag)
            dodge();continue
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':10})[0]
            continue
        if sy==446:return S().get('hp')
        obs=env.step({'keys':{},'hold_frames':4})[0]
    return 'timeout'
def try_spare():
    global obs
    if not nav_main(508):return 'navfail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    snap('xgd3_mercy')
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    yl=yellow>20
    log('spare yellow?',yl,'px',int(yellow))
    if yl:
        obs=env.press('z',6)
        obs=env.step({'keys':{},'hold_frames':15})[0]
        return 'spared'
    obs=env.press('x',6)
    obs=env.step({'keys':{},'hold_frames':10})[0]
    return 'white'
log('START hp',S().get('hp'),'mode lite')
log('initial text',msgtail(120))
act('beckon')
res=survive_turn('b')
log('after beckon hp',res)
for i in range(7):
    if res=='over' or not isinstance(res,int) or res<=0:break
    st=try_spare()
    if st=='spared':
        if S().get('in_battle') in (0,'0',False):log('WON');break
        res=survive_turn('sp');continue
    act('pet')
    res=survive_turn('p%d'%i)
    log('after pet',i,'hp',res)
log('END hp',S().get('hp'),'inbattle',S().get('in_battle'),'kills',S().get('kills'))
snap('xgd3_end')
