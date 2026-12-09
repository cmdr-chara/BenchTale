"""papyrus full-cycler v3: tuned hop dodge (hold 4 iters, trigger 55-110px),
heal whenever hp<=13, capture loop with re-entry. dense wave logging."""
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
out=open('runs/devin_swe1/xfight3.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def os_arrow(key):
    for _ in range(10):
        try:_susp.resume(env._pid)
        except Exception:pass
    _ipc._focus_game()
    time.sleep(0.1)
    _ipc._os_key(key,True)
    time.sleep(0.12)
    _ipc._os_key(key,False)
    time.sleep(0.3)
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
        time.sleep(0.3)
def room():return S().get('room_name')
def inbattle():return S().get('in_battle') in (1,'1',True)
def hp():
    try:return int(S().get('hp'))
    except Exception:return 0
def soul():return S().get('soul_x'),S().get('soul_y')
def menu_nav(tx,ty,tries=20):
    seen=[]
    # back out of any lingering submenu first, then re-verify we are at main menu
    press('x',3)
    stepwait(3)
    for _ in range(tries):
        sx,sy=soul()
        seen.append(sx)
        if sx is None or sy is None or not (440<=sy<=452):
            log('nav abort sx',sx,'sy',sy)
            return False
        if abs(sx-tx)<=8:
            log('nav ok',tx,'seen',seen[-6:])
            return True
        pre=sx
        d='right' if sx<tx else 'left'
        # try bridge arrow first (no focus dependency), fall back to os-level
        globals()['obs']=env.press(d,4)
        time.sleep(0.15)
        stepwait(2)
        sx2,_=soul()
        if sx2==pre:
            os_arrow(d)
            stepwait(3)
            sx2,_=soul()
        if sx2==pre:
            # arrow did not register - refocus hard and retry
            _ipc._focus_game()
            time.sleep(0.3)
            for _r in range(15):
                try:_susp.resume(env._pid)
                except Exception:pass
    log('nav fail target',tx,'seen',seen)
    return False
def survive_wave(tag,maxit=1000):
    firsthp=hp()
    for j in range(60):
        sx,sy=soul()
        mf=S().get('myfight')
        if not inbattle():return 'over'
        if sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2'):
            break
        press('z',4)
        time.sleep(0.26)
        stepwait(3)
    blthist={}
    hopstate=0
    cooldown=0
    wf=open('runs/devin_swe1/xwave_dense.log','a')
    for i in range(maxit):
        sx,sy=soul();mf=S().get('myfight')
        if not inbattle():return 'over'
        bs=parse_blt(S().get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            try:wf.write(str((tag,i,sx,sy,S().get('hp'),[b for b in bs if 0<b[0]<700]))+chr(10));wf.flush()
            except Exception:pass
            live=[]
            for b in bs:
                if not (150<b[0]<500):continue
                key=round(b[1])
                prev=blthist.get(key)
                if prev is not None and abs(b[0]-prev)<1:
                    blthist[key]=b[0]
                    continue
                blthist[key]=b[0]
                live.append(b)
            if i%2==0:
                press('z',2)
            else:
                globals()['obs']=env.step({'keys':{},'hold_frames':4})[0]
            continue
        if mf==2 or sx==-400:
            press('z',4)
            time.sleep(0.24)
            stepwait(3)
            continue
        if i%40==0:
            log('wave',tag,'mid i',i,'sx',sx,'sy',sy,'mf',mf,'hp',hp())
        if sy is not None and 440<=sy<=452:
            log('wave',tag,'end hp',firsthp,'->',hp(),'iter',i)
            return hp()
        globals()['obs']=env.step({'keys':{},'hold_frames':4})[0]
    return 'timeout'
def use_item(tag):
    sy0=soul()[1]
    if sy0 is None or not (440<=sy0<=452):
        snap(f'xf3_healfail{tag}')
        return 'fail-notmenu'
    if not menu_nav(353,446):
        snap(f'xf3_healfail{tag}')
        return 'fail-nav'
    press('z',5)
    stepwait(6)
    snap(f'xf3_itemmenu{tag}')
    # find first healing slot index from items_csv (19/20/21 are consumables)
    ic=str(S().get('items_csv') or '')
    ids=[int(x) for x in ic.replace(' ','').split(',') if x.strip().lstrip('-').isdigit()]
    tgt=-1
    for idx,v in enumerate(ids):
        if v in (19,20,21):
            tgt=idx
            break
    if tgt<0:
        log('no healing items left')
        press('x',5)
        stepwait(4)
        return 'fail-noitems'
    # hp-verify heal: mash deep into healing slots (any non-zero slot is a consumable),
    # alternating bridge/os downs. retry once with fewer downs if no heal.
    prehp=hp()
    for attempt,ndown in ((0,5),(1,2),(2,9)):
        for _ in range(ndown):
            globals()['obs']=env.press('down',3)
            time.sleep(0.1)
            os_arrow('down')
            time.sleep(0.08)
        stepwait(3)
        press('z',5)
        stepwait(8)
        if hp()>prehp:
            log('item used ndown',ndown,'hp',prehp,'->',hp(),'items',S().get('items_csv'))
            return 'done'
        snap(f'xf3_healmiss{tag}_{attempt}')
        if not inbattle():return 'over'
        sy1=soul()[1]
        if sy1 is None or not (440<=sy1<=452):
            return 'fail-notmenu'
        # still at menu: item menu likely closed - reopen via z
        press('z',5)
        stepwait(5)
    log('heal attempts exhausted hp',hp(),'items',S().get('items_csv'))
    return 'fail-noverify'
def do_check(tag):
    sy0=soul()[1]
    if sy0 is None or not (440<=sy0<=452):return 'fail-notmenu'
    if not menu_nav(193,446):return 'fail-nav'
    press('z',5);stepwait(4)
    press('z',5);stepwait(4)
    press('z',5);stepwait(8)
    return 'done'
def fight():
    zmash(5)
    for turn in range(1,20):
        if not inbattle():
            log('BATTLE ENDED turn',turn)
            return
        if hp()<=9:
            r=use_item(turn)
            log('heal',turn,r,'hp',hp())
        else:
            rc=do_check(turn)
            log('check',turn,rc,'hp',hp())
        rw=survive_wave(f't{turn}')
        log('wave',turn,rw,'hp',hp())
        if rw=='over':return
    log('fight turns exhausted')
def escape_garage():
    zmash(4)
    for d,n in [('left',10),('down',10),('left',6),('down',8)]:
        for _ in range(n):
            hold(d,10)
            if room()!='room_tundra_garage':break
        if room()!='room_tundra_garage':break
    log('escape end room',room())
def walk_to_fight(maxsteps=300):
    lastpx=0;stall=0
    for i in range(maxsteps):
        if inbattle():log('BATTLE at step',i);return True
        if room()=='room_tundra_garage':return False
        hold('right',11)
        if room()=='room_fogroom':
            press('z',2)
        elif i%4==3:press('z',3)
        px=S().get('px') or 0
        if px<=lastpx+2:
            stall+=1
        else:
            stall=0
        lastpx=px
        if stall>=3:
            # wedged: weave vertically to slip around the blocker
            for d in ('up','down','down','up','up','down'):
                hold(d,14)
                hold('right',11)
                if (S().get('px') or 0)>lastpx+4:break
            stall=0
        time.sleep(0.02)
    return inbattle()
for cycle in range(1,13):
    log('=== cycle',cycle,'room',room(),'inbattle',inbattle(),'hp',hp(),'items',S().get('items_csv'))
    if room()=='room_tundra_garage':
        escape_garage()
    if inbattle():
        fight()
        continue
    if walk_to_fight():
        zmash(4)
        fight()
    else:
        log('no fight reached room',room())
        snap(f'xf3_stuck{cycle}')
        break
    if room() not in ('room_tundra_garage','room_battle'):
        log('UNEXPECTED room - maybe past papyrus?',room())
        snap('xf3_unexpected')
        break
log('cycler done room',room(),'hp',hp(),'plot',S().get('plot'),'kills',S().get('kills'))
