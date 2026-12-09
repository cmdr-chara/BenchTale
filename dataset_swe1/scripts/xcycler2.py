"""cycler v2: high-jump dodge (hold up when bone near), aggressive healing, capture loops."""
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
out=open('runs/devin_swe1/xcycler2.log','w')
wlog=open('runs/devin_swe1/xwave_data2.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def press(k,n=4):
    global obs
    obs=env.press(k,n)
    time.sleep(0.28)
def stepwait(fr=5):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
def hold(d,n):
    global obs
    obs=env.step({'keys':{d:True},'hold_frames':n})[0]
def zmash(times=8):
    for _ in range(times):
        press('z',3)
def room():return S().get('room_name')
def inbattle():return S().get('in_battle') in (1,'1',True)
def revive():
    for _ in range(15):
        try:_susp.resume(env._pid)
        except Exception:pass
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
def menu_nav(tx,ty,tries=12):
    for _ in range(tries):
        sx,sy=S().get('soul_x'),S().get('soul_y')
        if (sx,sy)==(tx,ty):return True
        if sx is None or sy is None:return False
        if sx!=tx:press('right' if sx<tx else 'left',4)
        elif sy!=ty:press('down' if sy<ty else 'up',4)
        stepwait(4)
    return (S().get('soul_x'),S().get('soul_y'))==(tx,ty)
def survive_wave(tag,maxit=1700):
    firsthp=S().get('hp')
    staticcount=0
    lastblt=None
    sample=0
    # phase 0: advance act/speech text until the wave actually starts (soul in box)
    for j in range(60):
        s=S();sx,sy,mf=s.get('soul_x'),s.get('soul_y'),s.get('myfight')
        if not inbattle():return 'over'
        if sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2'):
            break  # wave active
        press('z',4)
        stepwait(4)
    for i in range(maxit):
        s=S();sx,sy=s.get('soul_x'),s.get('soul_y');mf=s.get('myfight')
        if not inbattle():return 'over'
        bs=parse_blt(s.get('blt'))
        inhell = sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2')
        if inhell:
            sample+=1
            if sample%15==0:
                wlog.write(f'{tag} i{i} soul {sx} {sy} hp {s.get("hp")} blt {bs[:6]}\n')
                wlog.flush()
            # live bullets: those in/near the box region x 200-440
            live=[b for b in bs if 150<b[0]<500]
            keys={}
            # jump when any live bullet is horizontally close and below-jumpable
            threat=[b for b in live if 0<b[0]-sx<95 and b[1]>320]
            closepass=[b for b in live if abs(b[0]-sx)<=40 and b[1]>320]
            if threat or closepass:
                keys['up']=True
            obs_step=env.step({'keys':keys,'hold_frames':4})[0]
            globals()['obs']=obs_step
            sig=str(bs[:3])
            if sig==lastblt:staticcount+=1
            else:staticcount=0;lastblt=sig
            if staticcount>=8 and staticcount%3==0:
                press('z',3)
            time.sleep(0.015)
            continue
        if mf==2 or sx==-400:
            press('z',4)
            stepwait(4)
            continue
        if sy==446:
            log('wave',tag,'end hp',firsthp,'->',s.get('hp'),'iter',i)
            return s.get('hp')
        globals()['obs']=env.step({'keys':{},'hold_frames':5})[0]
    return 'timeout'
def to_menu(maxit=80):
    for _ in range(maxit):
        s=S();sx,sy,mf=s.get('soul_x'),s.get('soul_y'),s.get('myfight')
        if sy==446:return True
        if sx is not None and sx>-100 and 255<(sy or 0)<430 and mf not in (2,'2'):return False
        if mf==2 or sx==-400:
            press('z',4);stepwait(4)
        else:
            stepwait(4)
    return S().get('soul_y')==446
def use_item():
    if S().get('soul_y')!=446:
        if not to_menu():return 'fail'
    if not menu_nav(353,446):return 'fail'
    press('z',5);stepwait(6)
    press('z',5);stepwait(8)
    log('item used hp',S().get('hp'))
    snap('xcy2_itemuse')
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
    if yellow>10 and onspare:
        press('z',5);stepwait(12)
        snap(f'xcy2_spared{tag}')
        return 'spared'
    press('x',5);stepwait(4)
    return 'white'
def fight():
    zmash(5)
    for turn in range(1,18):
        if not inbattle():
            log('BATTLE ENDED turn',turn,'room',room())
            return
        hp=S().get('hp')
        cs=check_spare(turn)
        if cs=='spared':
            log('SPARE-ATTEMPTED turn',turn)
            zmash(6)
            if not inbattle():log('FIGHT OVER after spare room',room());return
        if hp is not None and hp<=12:
            use_item()
        else:
            do_check(turn)
        rw=survive_wave(f't{turn}')
        log('wave',turn,rw,'hp',S().get('hp'))
        if rw=='over':return
    log('fight loop exhausted turns')
for cycle in range(1,9):
    log('=== cycle',cycle,'start room',room(),'inbattle',inbattle())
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
        log('no fight reached room',room())
        snap(f'xcy2_stuck{cycle}')
        break
    log('cycle',cycle,'end room',room(),'hp',S().get('hp'),'plot',S().get('plot'))
log('cycler done room',room(),'hp',S().get('hp'),'plot',S().get('plot'),'kills',S().get('kills'))
