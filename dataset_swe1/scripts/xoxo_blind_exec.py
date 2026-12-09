"""BLIND commit-verify executor for the y85-entry east-ending plan.
Position-only verification per slide (exact bench positions). Deviation/fall ->
free reset -> retry. On completion: multi-position scan verification + east endgame.
Self-locking single instance."""
import os,subprocess as _sp
_mypid=os.getpid()
_out=_sp.run(['powershell','-c',"Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object {$_.CommandLine -match 'xoxo_blind_exec'} | Select-Object -ExpandProperty ProcessId"],capture_output=True,text=True).stdout
for _p in _out.split():
    if _p.strip() and int(_p.strip())!=_mypid:
        _sp.run(['powershell','-c',f"Stop-Process -Id {_p.strip()} -Force"],capture_output=True)

import sys, json, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state

LOG=open('runs/devin_swe1/xoxo_blind_exec.log','w')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

pj=json.load(open('runs/devin_swe1/xoxo_plan_y85.json'))
PLAN=[(tuple(p[0]),p[1],tuple(p[2]),tuple(p[3])) for p in pj['plan']]
log(f'loaded y85 plan len{len(PLAN)}')

for _try in range(40):
    try:
        env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
        break
    except Exception:time.sleep(5)
else:raise SystemExit('no connect')

def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def battle():return obs['state']['in_battle']
def flee():
    global obs
    for _ in range(80):
        if not battle():return True
        obs=step(env,{'right':True},2)[0]
        obs=step(env,{'z':True},2)[0]
    return not battle()
def settle(maxpoll=50):
    global obs
    pm=None;stable=0
    for j in range(maxpoll):
        obs=step(env,{},3)[0]
        p=pos()
        if room()!='room_tundra_iceentrance':return p,'leave'
        if p==pm:
            stable+=1
            if stable>=2:return p,'rest'
        else:stable=0
        pm=p
    return pos(),'timeout'
def slide(d):
    global obs
    obs=step(env,{d:True},12)[0]
    return settle()
def scan():return scan_state(np.array(obs['screen']))
def scanstr(st):return ''.join(st.get(i,'?') for i in range(12))
def restore():
    global obs
    for i in range(40):
        if room()!='room_tundra_icehole':break
        if pos()[0]>28:obs=step(env,{'left':True},8)[0]
        else:break
    for i in range(40):
        if room()!='room_tundra_icehole':break
        obs=step(env,{'up':True},10)[0]
    return room()=='room_tundra_iceentrance'
def exit_west():
    global obs
    for i in range(200):
        if room()!='room_tundra_iceentrance':return True
        if battle():flee();return False
        x,y=pos()
        keys={'left':True,'x':True}
        if y<115:keys['down']=True
        elif y>130:keys['up']=True
        obs=step(env,keys,4)[0]
        for j in range(4):obs=step(env,{},2)[0]
    return False
def reenter():
    global obs
    for i in range(150):
        if room()!='room_tundra_lesserdog':break
        if battle():flee();break
        x,y=pos()
        keys={'right':True}
        if y<126:keys['down']=True
        elif y>136:keys['up']=True
        obs=step(env,keys,6)[0]
    return room()=='room_tundra_iceentrance'
def walk_to(tx,ty,tol=4,maxit=400):
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        if battle():flee();return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dy)>=abs(dx) and abs(dy)>2:
            keys['down' if dy>0 else 'up']=True
        elif abs(dx)>2:
            keys['right' if dx>0 else 'left']=True
        if not keys:return True
        keys['x']=True
        obs=step(env,keys,4)[0]
        for j in range(4):
            obs=step(env,{},2)[0]
            if room()!='room_tundra_iceentrance':return False
    return False

log(f'BLINDEXEC room{room()} pos{pos()}')
deadline=time.time()+3600
attempt=0
while time.time()<deadline:
    attempt+=1
    log(f'--- attempt {attempt} ---')
    if battle():flee();continue
    r=room()
    if r=='room_tundra_icehole':restore()
    if r=='room_tundra_randoblock':
        # walk back east
        for i in range(300):
            if room()!='room_tundra_randoblock':break
            if battle():flee();break
            x,y=pos()
            keys={'right':True,'x':True}
            if y<112:keys['down']=True
            elif y>122:keys['up']=True
            obs=step(env,keys,5)[0]
            for j in range(4):obs=step(env,{},2)[0]
    if room()=='room_tundra_iceentrance':exit_west()
    if room()=='room_tundra_lesserdog':reenter()
    if room()!='room_tundra_iceentrance':
        log('reset failed');continue
    log(f'reset done pos{pos()}')
    if not walk_to(17,86):
        log('walk-in failed');continue
    log(f'at entry pos{pos()} executing')
    broken=False
    for idx,(a,d,c,flips) in enumerate(PLAN):
        if battle():flee();broken=True;break
        p0=pos()
        e,stt=slide(d)
        if stt!='rest':
            log(f'  step{idx} {d}: LEFT/FELL at {e}')
            broken=True;break
        dist=((e[0]-c[0])**2+(e[1]-c[1])**2)**0.5
        log(f'  step{idx} {d} {p0}->{e} exp{c} dist{round(dist)}')
        if dist>16:
            log('  abort: variance');broken=True;break
    if broken:continue
    log(f'PLAN EXECUTED pos{pos()}')
    save(obs,'planexecuted')
    # multi-position scan verification: scan here, then walk west a bit and scan again
    agg={}
    for nm in range(3):
        st=scan()
        for i in range(12):
            if st.get(i) in 'BRG':agg[i]=st[i]
        if nm<2:
            obs=step(env,{'left':True},6)[0]
            for j in range(6):obs=step(env,{},2)[0]
    ss=''.join(agg.get(i,'?') for i in range(12))
    log(f'AGGREGATE SCAN {ss}')
    save(obs,'finalscan')
    if ss.count('R')>=11:
        log('ALL RED - endgame east probe')
        for probe in range(40):
            obs=step(env,{'right':True,'x':True},5)[0]
            for j in range(5):obs=step(env,{},2)[0]
            pp=pos();rm=room()
            if rm!='room_tundra_iceentrance':
                log(f'ROOM CHANGE {rm} at {pp} - PUZZLE COMPLETE!')
                save(obs,'roomchange')
                break
            if battle():flee()
            if probe%8==7:
                save(obs,f'endgame{probe}')
                log(f'  endgame{probe} pos{pp}')
        break
    else:
        log('not all red - resetting for retry')
log('BLINDEND')
sys.exit(0)
