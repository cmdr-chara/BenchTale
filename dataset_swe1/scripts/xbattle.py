"""definitive greater dog battle: correct act positions, wave recording, dodge, spare detection.
sequence: beckon -> play -> pet -> sparecheck -> (fallback probes)"""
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
out=open('runs/devin_swe1/xbattle.log','w')
def log(*a):
    m=' '.join(str(x) for x in a)
    print(m,flush=True);out.write(m+'\n');out.flush()
def menu_nav(tx,ty):
    global obs
    for _ in range(14):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==(tx,ty):return True
        if sx is None or sy is None:return False
        if sx!=tx:obs=env.press('right' if sx<tx else 'left',5)
        elif sy!=ty:obs=env.press('down' if sy<ty else 'up',5)
    return (S().get('soul_x'),S().get('soul_y'))==(tx,ty)
def is_menu_screen():
    """menu buttons visible = menu state (not bullet hell). ACT button orange at ~(230,445)."""
    scr=np.array(obs['screen'])
    px=scr[440:460,180:230]
    orange=((px[:,:,0]>150)&(px[:,:,1]>60)&(px[:,:,1]<170)&(px[:,:,2]<80)).sum()
    return orange>30
def wave(tag):
    """survive one attack wave with horizontal dodge; log bullet data."""
    global obs
    firsthp=S().get('hp')
    for i in range(700):
        s=S();sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        if s.get('in_battle') in (0,'0',False):return 'over'
        bs=parse_blt(s.get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2') and not is_menu_screen()
        if inhell:
            if i%6==0:log('W',tag,i,'soul',sx,sy,'blt',[(round(b[0]),round(b[1])) for b in bs[:5]],'n',len(bs))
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
        if sy==446:
            log('wave',tag,'end hp',firsthp,'->',s.get('hp'))
            return s.get('hp')
        if is_menu_screen() and sy in (278,310,342):
            obs=env.press('x',5)
            obs=env.step({'keys':{},'hold_frames':6})[0]
            continue
        obs=env.step({'keys':{},'hold_frames':4})[0]
    return 'timeout'
def to_menu():
    global obs
    for _ in range(60):
        s=S();sx,sy,mf=s.get('soul_x'),s.get('soul_y'),s.get('myfight')
        if sy==446:return True
        if sx is not None and sx>-100 and 255<(sy or 0)<430 and mf not in (2,'2'):return False
        if mf==2 or sx==-400:
            obs=env.press('z',4)
            obs=env.step({'keys':{},'hold_frames':8})[0]
        else:
            obs=env.step({'keys':{},'hold_frames':5})[0]
    return S().get('soul_y')==446
def do_act(tx,ty,name):
    global obs
    if S().get('soul_y')!=446:
        if not to_menu():
            r=wave('pre'+name)
            log('pre-wave',name,r)
            if r=='over':return 'over'
    if S().get('soul_y')!=446:to_menu()
    if S().get('soul_y')!=446:log(name,'no menu');return 'fail'
    if not menu_nav(193,446):log(name,'navact fail');return 'fail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    ok=menu_nav(tx,ty)
    log(name,'actnav',ok,S().get('soul_x'),S().get('soul_y'))
    if not ok:return 'fail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':12})[0]
    snap(f'xb_{name}')
    # capture second text line if any
    obs=env.press('z',5)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    snap(f'xb_{name}b')
    return 'done'
def check_spare(tag):
    global obs
    if S().get('soul_y')!=446:to_menu()
    if not menu_nav(508,446):log('spare navfail');return 'navfail'
    obs=env.press('z',6)
    obs=env.step({'keys':{},'hold_frames':8})[0]
    onspare=(S().get('soul_x'),S().get('soul_y'))==(64,278)
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    log('sparecheck',tag,'yellow',int(yellow),'onspare',onspare)
    snap(f'xb_spare_{tag}')
    if yellow>10 and onspare:
        obs=env.press('z',6)
        obs=env.step({'keys':{},'hold_frames':16})[0]
        return 'spared'
    obs=env.press('x',6)
    obs=env.step({'keys':{},'hold_frames':6})[0]
    obs=env.press('x',6)
    obs=env.step({'keys':{},'hold_frames':6})[0]
    return 'white'
log('battle start hp',S().get('hp'),'soul',S().get('soul_x'),S().get('soul_y'))
# sequence
plan=[(64,310,'beckon'),(324,310,'play'),(324,278,'pet'),(64,342,'ignore'),(64,342,'ignore2'),(324,278,'pet2'),(64,342,'ignore3')]
for tx,ty,name in plan:
    if S().get('in_battle') in (0,'0',False):log('battle end detected');break
    cs=check_spare('pre'+name)
    log('sparestatus',cs)
    if cs=='spared':
        log('SPARED-CHECK-WIN')
        break
    r=do_act(tx,ty,name)
    log(name,'actresult',r)
    if r=='over':break
    r=wave(name)
    log(name,'wave',r)
    if r=='over':
        log('died-or-won hp',S().get('hp'),'inbattle',S().get('in_battle'))
        break
log('end hp',S().get('hp'),'inbattle',S().get('in_battle'),'kills',S().get('kills'))
