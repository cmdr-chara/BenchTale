"""full autonomous cycle: escape garage -> walk to fogroom -> trigger fight -> survive with items+healing.
designed for repetition: capture loops advance narrative, survival may win outright."""
import sys,ast,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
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
out=open('runs/devin_swe1/xcycle.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def press(k,n=4):
    global obs
    obs=env.press(k,n)
    time.sleep(0.3)
def stepwait(fr=5):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
def hold(d,n):
    global obs
    obs=env.step({'keys':{d:True},'hold_frames':n})[0]
def zmash(times=8):
    for _ in range(times):
        press('z',3)
        time.sleep(0.35)
def room():return S().get('room_name')
# PHASE 1: escape garage
def escape_garage():
    if room()!='room_tundra_garage':return
    log('escaping garage')
    zmash(4)
    for d,n in [('left',10),('down',10),('left',6),('down',8)]:
        for _ in range(n):
            hold(d,10)
            if room()!='room_tundra_garage':break
        if room()!='room_tundra_garage':break
    log('after escape room',room())
# PHASE 2: walk east through residential + fogroom into fight
def walk_to_fight():
    log('walking east to fight from',room())
    weave=0
    for i in range(160):
        if S().get('in_battle') in (1,'1',True):
            log('BATTLE step',i);return True
        hold('right',11)
        if i%4==3:press('z',3)
        if room()=='room_tundra_town' and i%6==5:
            hold('up' if weave%2 else 'down',7)
            weave+=1
        time.sleep(0.03)
    return S().get('in_battle') in (1,'1',True)
# PHASE 3: fight
def menu_nav(tx,ty,tries=12):
    for _ in range(tries):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==(tx,ty):return True
        if sx is None or sy is None:return False
        if sx!=tx:press('right' if sx<tx else 'left',4)
        elif sy!=ty:press('down' if sy<ty else 'up',4)
        stepwait(4)
    return (S().get('soul_x'),S().get('soul_y'))==(tx,ty)
def survive_wave(tag,maxit=1600):
    jumpcd=0
    firsthp=S().get('hp')
    staticcount=0
    lastblt=None
    lastmenu=0
    for i in range(maxit):
        s=S();sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        if s.get('in_battle') in (0,'0',False):return 'over'
        bs=parse_blt(s.get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            keys={}
            near=[b for b in bs if abs(b[0]-sx)<58 and b[1]>325]
            if near and (sy or 0)>350 and jumpcd<=0:
                keys['up']=True;jumpcd=10
            elif jumpcd>0:
                if jumpcd>4:keys['up']=True
                jumpcd-=1
            obs_step=env.step({'keys':keys,'hold_frames':4})[0]
            globals()['obs']=obs_step
            sig=str(bs[:3])
            if sig==lastblt:staticcount+=1
            else:staticcount=0;lastblt=sig
            # aggressive zmash when bullets frozen (monologue pause)
            if staticcount>=10 and staticcount%4==0:
                press('z',3)
            time.sleep(0.02)
            continue
        if mf==2 or sx==-400:
            press('z',4)
            stepwait(5)
            continue
        if sy==446:
            log('wave',tag,'end hp',firsthp,'->',s.get('hp'),'iter',i)
            return s.get('hp')
        obs_step=env.step({'keys':{},'hold_frames':5})[0]
        globals()['obs']=obs_step
    return 'timeout'
def to_menu(maxit=80):
    for _ in range(maxit):
        s=S();sx,sy,mf=s.get('soul_x'),s.get('soul_y'),s.get('myfight')
        if sy==446:return True
        if sx is not None and sx>-100 and 255<(sy or 0)<430 and mf not in (2,'2'):return False
        if mf==2 or sx==-400:
            press('z',4);stepwait(5)
        else:
            stepwait(5)
    return S().get('soul_y')==446
def use_item():
    if S().get('soul_y')!=446:
        if not to_menu():return 'fail'
    if not menu_nav(353,446):return 'fail'
    press('z',5);stepwait(6)
    press('z',5);stepwait(8)
    log('item used hp',S().get('hp'))
    return 'done'
def do_check(tag):
    if S().get('soul_y')!=446:
        if not to_menu():
            r=survive_wave('pre')
            if r=='over':return 'over'
    if S().get('soul_y')!=446:to_menu()
    if S().get('soul_y')!=446:return 'fail'
    if not menu_nav(193,446):return 'fail'
    press('z',5);stepwait(5)
    press('z',5);stepwait(5)
    if not menu_nav(64,278):return 'fail'
    press('z',5);stepwait(8)
    snap(f'xcy_act{tag}')
    return 'done'
def check_spare(tag):
    if S().get('soul_y')!=446:
        if not to_menu():return 'navfail'
    if not menu_nav(508,446):return 'navfail'
    press('z',5);stepwait(5)
    onspare=(S().get('soul_x'),S().get('soul_y'))==(64,278)
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    log('sparecheck',tag,'yellow',int(yellow))
    snap(f'xcy_spare{tag}')
    if yellow>10 and onspare:
        press('z',5);stepwait(12)
        return 'spared'
    press('x',5);stepwait(4)
    return 'white'
def fight():
    zmash(5)
    items_used=0
    for turn in range(1,18):
        if S().get('in_battle') in (0,'0',False):
            log('BATTLE ENDED turn',turn,'room',room())
            return
        hp=S().get('hp')
        cs=check_spare(turn)
        if cs=='spared':
            log('SPARE-ATTEMPTED turn',turn)
            zmash(5)
            if S().get('in_battle') in (0,'0',False):log('VICTORY??');return
        if hp is not None and hp<=9:
            r=use_item()
            items_used+=1
            log('healed turn',turn,'r',r,'total items',items_used)
        else:
            r=do_check(turn)
        rw=survive_wave(f't{turn}')
        log('wave',turn,rw,'hp',S().get('hp'))
        if rw=='over':return
    log('fight loop exhausted')
# MAIN
log('cycle start room',room())
escape_garage()
if walk_to_fight():
    zmash(6)
    fight()
else:
    log('no fight triggered room',room())
    snap('xcy_nofight')
log('cycle end room',room(),'hp',S().get('hp'),'plot',S().get('plot'))
