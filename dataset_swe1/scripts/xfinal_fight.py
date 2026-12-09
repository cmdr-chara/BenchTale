"""DEFINITIVE papyrus fighter: os-level arrows for menu nav, bridge z/x, jump dodge, heal-first."""
import sys,ast,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from undertale_bench import ipc as _ipc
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
out=open('runs/devin_swe1/xfinal.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def os_arrow(key):
    _ipc._focus_game()
    time.sleep(0.08)
    _ipc._os_key(key,True)
    time.sleep(0.09)
    _ipc._os_key(key,False)
    time.sleep(0.3)
def press(k,n=3):
    global obs
    obs=env.press(k,n)
def stepwait(fr=4):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
def zmash(times=6):
    for _ in range(times):
        press('z',3)
        time.sleep(0.35)
def inbattle():return S().get('in_battle') in (1,'1',True)
def hp():
    try:return int(S().get('hp'))
    except Exception:return 0
def soul():
    return S().get('soul_x'),S().get('soul_y')
def menu_nav(tx,ty,tries=14):
    for _ in range(tries):
        sx,sy=soul()
        if (sx,sy)==(tx,ty):return True
        if sx is None or sy is None:return False
        if sy!=446:return False  # not at main menu
        if sx!=tx:
            os_arrow('right' if sx<tx else 'left')
        stepwait(3)
    return soul()==(tx,ty)
def sub_nav(tx,ty,tries=10):
    # grid navigation inside submenu with os arrows
    for _ in range(tries):
        sx,sy=soul()
        if (sx,sy)==(tx,ty):return True
        if sx is None or sy is None:return False
        if sx!=tx:os_arrow('right' if sx<tx else 'left')
        elif sy!=ty:os_arrow('down' if sy<ty else 'up')
        stepwait(3)
    return soul()==(tx,ty)
def survive_wave(tag,maxit=900):
    firsthp=hp()
    # push text into wave
    for j in range(50):
        sx,sy=soul()
        mf=S().get('myfight')
        if not inbattle():return 'over'
        if sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2'):
            break
        press('z',4)
        time.sleep(0.3)
        stepwait(3)
    zc=0
    for i in range(maxit):
        s=S();sx,sy=soul();mf=s.get('myfight')
        if not inbattle():return 'over'
        bs=parse_blt(s.get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            keys={}
            live=[b for b in bs if 150<b[0]<500]
            threat=[b for b in live if 0<b[0]-sx<100 and b[1]>320]
            closepass=[b for b in live if abs(b[0]-sx)<=42 and b[1]>320]
            if threat or closepass:
                keys['up']=True
            globals()['obs']=env.step({'keys':keys,'hold_frames':4})[0]
            zc+=1
            if zc%12==0:
                press('z',3)
            time.sleep(0.012)
            continue
        if mf==2 or sx==-400:
            press('z',4)
            time.sleep(0.25)
            stepwait(3)
            continue
        if sy==446:
            log('wave',tag,'end hp',firsthp,'->',hp(),'iter',i)
            return hp()
        globals()['obs']=env.step({'keys':{},'hold_frames':4})[0]
    return 'timeout'
def use_item(tag):
    sx,sy=soul()
    if sy!=446:
        log('item skip: not at menu',soul())
        return 'fail'
    if not menu_nav(353,446):
        log('item navfail',soul())
        return 'fail'
    press('z',5)
    stepwait(5)
    snap(f'xff_itemlist{tag}')
    # navigate to Bisicle at right-column-top (324,278) - slot0 is TuffGlove (useless)
    sub_nav(324,278)
    press('z',5)
    stepwait(8)
    log('item used hp',hp(),'items',S().get('items_csv'))
    snap(f'xff_itemdone{tag}')
    return 'done'
def do_check(tag):
    sx,sy=soul()
    if sy!=446:
        log('check skip not at menu',soul())
        return 'fail'
    if not menu_nav(193,446):
        log('act navfail',soul())
        return 'fail'
    press('z',5)
    stepwait(4)
    press('z',5)  # select enemy (only 1)
    stepwait(4)
    if not sub_nav(64,278):
        log('sub navfail',soul())
    press('z',5)
    stepwait(8)
    snap(f'xff_check{tag}')
    return 'done'
def check_spare(tag):
    sx,sy=soul()
    if sy!=446:return 'navfail'
    if not menu_nav(508,446):return 'navfail'
    press('z',5)
    stepwait(5)
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    log('sparecheck',tag,'yellow',int(yellow),'soul',soul())
    snap(f'xff_mercy{tag}')
    if yellow>10:
        press('z',5)
        stepwait(12)
        return 'spared'
    press('x',5)
    stepwait(4)
    return 'white'
log('final fight start hp',hp(),'inbattle',inbattle())
zmash(5)
for turn in range(1,16):
    if not inbattle():
        log('BATTLE ENDED turn',turn,'room',S().get('room_name'))
        break
    cs=check_spare(turn)
    if cs=='spared':
        log('SPARE-ATTEMPTED turn',turn)
        zmash(6)
        if not inbattle():
            log('FIGHT ENDED after spare')
            break
    if hp()<=15:
        r=use_item(turn)
        log('heal attempt',turn,r,'hp',hp())
    else:
        r=do_check(turn)
        log('check',turn,r)
    rw=survive_wave(f't{turn}')
    log('wave',turn,rw,'hp now',hp())
    if rw=='over':
        break
log('end hp',hp(),'inbattle',inbattle(),'room',S().get('room_name'))
