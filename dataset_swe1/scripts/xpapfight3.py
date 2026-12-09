"""papyrus round 3 fighter: real-time, item healing, patient waves, acts probe, capture-loop tolerant."""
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
out=open('runs/devin_swe1/xpapfight3.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def press(k,n=4):
    global obs
    obs=env.press(k,n)
    time.sleep(0.35)
def stepwait(fr=5):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
def menu_nav(tx,ty,tries=12):
    global obs
    for _ in range(tries):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==(tx,ty):return True
        if sx is None or sy is None:return False
        if sx!=tx:press('right' if sx<tx else 'left',4)
        elif sy!=ty:press('down' if sy<ty else 'up',4)
        stepwait(4)
    return (S().get('soul_x'),S().get('soul_y'))==(tx,ty)
def survive_wave(tag,maxit=1400):
    global obs
    jumpcd=0
    firsthp=S().get('hp')
    staticcount=0
    lastblt=None
    for i in range(maxit):
        s=S();sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        if s.get('in_battle') in (0,'0',False):return 'over'
        bs=parse_blt(s.get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            keys={}
            near=[b for b in bs if abs(b[0]-sx)<48 and b[1]>325]
            if near and (sy or 0)>352 and jumpcd<=0:
                keys['up']=True;jumpcd=8
            elif jumpcd>0:
                if jumpcd>3:keys['up']=True
                jumpcd-=1
            obs=env.step({'keys':keys,'hold_frames':4})[0]
            # static-bullet detection -> mash z to clear monologue
            sig=str(bs[:3])
            if sx is not None and sx>-100 and mf not in (2,'2'):
                if sig==lastblt:staticcount+=1
                else:staticcount=0;lastblt=sig
                if staticcount in (18,30,42):
                    press('z',3)
            time.sleep(0.02)
            continue
        if mf==2 or sx==-400:
            press('z',4)
            stepwait(6)
            continue
        if sy==446:
            log('wave',tag,'end hp',firsthp,'->',s.get('hp'),'iter',i)
            return s.get('hp')
        obs=env.step({'keys':{},'hold_frames':5})[0]
    return 'timeout'
def to_menu(maxit=70):
    global obs
    for _ in range(maxit):
        s=S();sx,sy,mf=s.get('soul_x'),s.get('soul_y'),s.get('myfight')
        if sy==446:return True
        if sx is not None and sx>-100 and 255<(sy or 0)<430 and mf not in (2,'2'):return False
        if mf==2 or sx==-400:
            press('z',4)
            stepwait(6)
        else:
            obs=env.step({'keys':{},'hold_frames':5})[0]
    return S().get('soul_y')==446
def use_item():
    global obs
    if S().get('soul_y')!=446:
        if not to_menu():return 'fail'
    if not menu_nav(353,446):return 'fail'
    press('z',5);stepwait(6)
    press('z',5);stepwait(8)  # select first item (grid pos 64,278 default)
    snap('xpf3_item')
    log('used item hp now',S().get('hp'))
    return 'done'
def do_act(col,row,tag):
    global obs
    if S().get('soul_y')!=446:
        if not to_menu():
            r=survive_wave('pre')
            if r=='over':return 'over'
    if S().get('soul_y')!=446:to_menu()
    if S().get('soul_y')!=446:return 'fail'
    if not menu_nav(193,446):return 'fail'
    press('z',5);stepwait(6)
    press('z',5);stepwait(6)  # select enemy
    tx,ty=(64 if col==1 else 324),(278+row*32)
    if not menu_nav(tx,ty):return 'fail'
    press('z',5);stepwait(10)
    snap(f'xpf3_act_{tag}')
    return 'done'
def check_spare(tag):
    global obs
    if S().get('soul_y')!=446:
        if not to_menu():return 'navfail'
    if not menu_nav(508,446):return 'navfail'
    press('z',5);stepwait(6)
    onspare=(S().get('soul_x'),S().get('soul_y'))==(64,278)
    scr=np.array(obs['screen'])
    region=scr[270:300,70:200]
    yellow=((region[:,:,0]>200)&(region[:,:,1]>200)&(region[:,:,2]<100)).sum()
    log('sparecheck',tag,'yellow',int(yellow),'onspare',onspare)
    snap(f'xpf3_spare{tag}')
    if yellow>10 and onspare:
        press('z',5);stepwait(12)
        return 'spared'
    press('x',5);stepwait(5)
    return 'white'
log('round3 start hp',S().get('hp'),'items',S().get('items_csv'))
# advance intro
for _ in range(5):
    press('z',4);stepwait(7)
acts_plan=[('insult',1,1),('check',1,0),('flirt',2,1),(None,0,0)]
for turn in range(1,16):
    if S().get('in_battle') in (0,'0',False):log('BATTLE ENDED turn',turn);break
    hp=S().get('hp')
    if hp is not None and hp<=8 and turn>1:
        log('healing hp',hp)
        use_item()
        rw=survive_wave(f'heal{turn}')
        log('healwave',turn,rw)
        if rw=='over':break
        continue
    cs=check_spare(turn)
    if cs=='spared':
        log('SPARE-ATTEMPTED turn',turn)
        for _ in range(5):
            press('z',4);stepwait(7)
        if S().get('in_battle') in (0,'0',False):log('VICTORY?');break
    an,col,row=acts_plan[min(turn-1,len(acts_plan)-1)] if turn<=len(acts_plan) else (None,0,0)
    if an:
        r=do_act(col,row,f'{an}{turn}')
        log('act',an,turn,r)
        if r=='over':break
    else:
        # no act - just survive: press z to advance? no - need to select something. use check (harmless)
        r=do_act(1,0,f'chk{turn}')
        log('act-check',turn,r)
        if r=='over':break
    rw=survive_wave(f't{turn}')
    log('wave',turn,rw)
    if rw=='over':break
log('end hp',S().get('hp'),'inbattle',S().get('in_battle'),'room',S().get('room_name'))
