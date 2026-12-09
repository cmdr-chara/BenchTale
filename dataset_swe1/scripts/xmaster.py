"""master cycler: full loop with os-arrow navigation and proper healing."""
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
out=open('runs/devin_swe1/xmaster.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def os_arrow(key):
    _ipc._focus_game()
    time.sleep(0.08)
    _ipc._os_key(key,True)
    time.sleep(0.09)
    _ipc._os_key(key,False)
    time.sleep(0.28)
def press(k,n=3):
    global obs
    obs=env.press(k,n)
def stepwait(fr=4):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
def hold(d,n):
    global obs
    obs=env.step({'keys':{d:True},'hold_frames':n})[0]
def zmash(times=6):
    for _ in range(times):
        press('z',3)
        time.sleep(0.35)
def room():return S().get('room_name')
def inbattle():return S().get('in_battle') in (1,'1',True)
def hp():
    try:return int(S().get('hp'))
    except Exception:return 0
def soul():return S().get('soul_x'),S().get('soul_y')
def revive():
    for _ in range(15):
        try:_susp.resume(env._pid)
        except Exception:pass
def menu_nav(tx,ty,tries=14):
    for _ in range(tries):
        sx,sy=soul()
        if (sx,sy)==(tx,ty):return True
        if sx is None or sy!=446:return False
        if sx!=tx:os_arrow('right' if sx<tx else 'left')
        stepwait(3)
    return soul()==(tx,ty)
def sub_nav(tx,ty,tries=10):
    for _ in range(tries):
        sx,sy=soul()
        if (sx,sy)==(tx,ty):return True
        if sx is None:return False
        if sx!=tx:os_arrow('right' if sx<tx else 'left')
        elif sy!=ty:os_arrow('down' if sy<ty else 'up')
        stepwait(3)
    return soul()==(tx,ty)
def escape_garage():
    zmash(4)
    for d,n in [('left',10),('down',10),('left',6),('down',8)]:
        for _ in range(n):
            hold(d,10)
            if room()!='room_tundra_garage':break
        if room()!='room_tundra_garage':break
    log('escape end room',room())
def walk_to_fight(maxsteps=200):
    weave=0
    for i in range(maxsteps):
        if inbattle():log('BATTLE at step',i);return True
        if room()=='room_tundra_garage':return False
        hold('right',11)
        if i%4==3:press('z',3)
        if room()=='room_tundra_town' and i%6==5:
            hold('up' if weave%2 else 'down',7)
            weave+=1
        time.sleep(0.02)
    return inbattle()
def survive_wave(tag,maxit=900):
    firsthp=hp()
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
    blthist={}
    for i in range(maxit):
        sx,sy=soul();mf=S().get('myfight')
        if not inbattle():return 'over'
        bs=parse_blt(S().get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            if i%12==0:
                try:
                    with open('runs/devin_swe1/xwave_special.log','a') as wf:
                        wf.write(str((tag,i,sx,sy,S().get('hp'),bs[:7]))+chr(10))

                except Exception:pass
            keys={}
            live=[]
            for b in bs:
                if not (150<b[0]<500):continue
                key=(round(b[1]))
                prev=blthist.get(key)
                # exclude bullets that never move horizontally (static objects like the 318,365 one)
                if prev is not None and abs(b[0]-prev)<1:
                    blthist[key]=b[0]
                    continue
                blthist[key]=b[0]
                live.append(b)
            threat=[b for b in live if 0<b[0]-sx<95 and b[1]>=340]
            if threat:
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
    if soul()[1]!=446:
        snap(f'xm_healfail{tag}')
        return 'fail-notmenu'
    if not menu_nav(353,446):
        snap(f'xm_healfail{tag}')
        return 'fail-nav'
    press('z',5)
    stepwait(6)
    # cursor starts at slot0 (64,278)=glove; one os-right moves to slot1=healing item
    os_arrow('right')
    stepwait(3)
    snap(f'xm_itemsel{tag}')
    press('z',5)
    stepwait(8)
    log('item used hp',hp(),'items',S().get('items_csv'))
    return 'done'
def do_check(tag):
    if soul()[1]!=446:return 'fail-notmenu'
    if not menu_nav(193,446):return 'fail-nav'
    press('z',5)
    stepwait(4)
    press('z',5)
    stepwait(4)
    press('z',5)
    stepwait(8)
    return 'done'
def check_spare(tag):
    if soul()[1]!=446:return 'navfail'
    if not menu_nav(508,446):return 'navfail'
    press('z',5)
    stepwait(5)
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    log('sparecheck',tag,'yellow',int(yellow))
    if yellow>10:
        press('z',5)
        stepwait(12)
        snap(f'xm_spared{tag}')
        return 'spared'
    press('x',5)
    stepwait(4)
    return 'white'
def fight():
    zmash(5)
    for turn in range(1,18):
        if not inbattle():
            log('BATTLE ENDED turn',turn,'room',room())
            return
        cs=check_spare(turn) if turn>=4 else 'skip'
        if cs=='spared':
            log('SPARE-ATTEMPTED turn',turn)
            zmash(6)
            if not inbattle():
                log('FIGHT ENDED after spare')
                return
        if turn==4 or hp()<=10:
            r=use_item(turn)
            log('heal',turn,r,'hp',hp())
        else:
            r=do_check(turn)
        rw=survive_wave(f't{turn}')
        log('wave',turn,rw,'hp',hp())
        if rw=='over':return
    log('fight turns exhausted')
for cycle in range(1,12):
    log('=== cycle',cycle,'room',room(),'inbattle',inbattle(),'hp',hp())
    revive()
    if room()=='room_tundra_garage':
        escape_garage()
    if inbattle():
        fight()
        continue
    if walk_to_fight():
        zmash(5)
        fight()
    else:
        log('no fight room',room())
        snap(f'xm_stuck{cycle}')
        break
    log('cycle',cycle,'end room',room(),'hp',hp(),'plot',S().get('plot'))
    if room() not in ('room_tundra_garage','room_battle'):
        log('UNEXPECTED room - maybe past papyrus?',room())
        snap('xm_unexpected')
        break
log('master done room',room(),'hp',hp(),'plot',S().get('plot'),'kills',S().get('kills'))
