"""East-ending exact-once executor: plan ends at (240,168) east column,
final slide flips tiles 6+11. Then endgame: probe east off-ice for trigger.
Verify+reset+retry loop as before."""
import sys, json, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state

LOG=open('runs/devin_swe1/xoxo_exec_y120.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

pj=json.load(open('runs/devin_swe1/xoxo_plan_y120.json'))
PLAN=[(tuple(p[0]),p[1],tuple(p[2]),tuple(p[3])) for p in pj['plan']]
log(f'loaded eastend plan len{len(PLAN)}')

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
def scan():
    return scan_state(np.array(obs['screen']))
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
def walk_to(tx,ty,tol=4,maxit=600):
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
def expected_mask(upto):
    m=0
    for i in range(upto+1):
        for t in PLAN[i][3]:m|=1<<t
    return m
def scan_match(st,mask):
    unknown=sum(1 for i in range(12) if st.get(i) not in 'BRG')
    if unknown>4:return False,True
    bad=[]
    for i in range(12):
        c=st.get(i,'?')
        if c not in 'BRG':continue
        flipped=bool(mask&(1<<i))
        if flipped and c!='R':bad.append((i,c,'shouldR'))
        if not flipped and c=='R':bad.append((i,c,'notR'))
    return True,not bad

log(f'Y120START room{room()} pos{pos()}')
deadline=time.time()+3600
attempt=0
while time.time()<deadline:
    attempt+=1
    log(f'--- attempt {attempt} ---')
    if battle():flee();continue
    r=room()
    if r=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()=='room_tundra_lesserdog':reenter()
    if room()!='room_tundra_iceentrance':
        log('reset failed');continue
    log(f'reset done pos{pos()}')
    if not walk_to(17,119):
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
        mask=expected_mask(idx)
        st=scan()
        conf,ok=scan_match(st,mask)
        note='' if ok else ' SCANMISMATCH'
        log(f'  step{idx} {d} {p0}->{e} exp{c} dist{dist:.0f} scan{scanstr(st)}{note}')
        if dist>16:
            log('  abort: variance');broken=True;break
        if conf and not ok:
            log('  abort: scan');broken=True;break
    if broken:continue
    st=scan()
    ss=scanstr(st)
    log(f'PLAN COMPLETE scan {ss} pos{pos()}')
    save(obs,'plancomplete')
    if ss.count('R')>=10:
        log('ALL RED - ENDGAME: probing east trigger')
        save(obs,'allred')
        # step east off the ice, probe for trigger/spikes/cutscene
        for probe in range(30):
            p0=pos()
            obs=step(env,{'right':True,'x':True},5)[0]
            for j in range(5):obs=step(env,{},2)[0]
            p=pos()
            rm=room()
            if rm!='room_tundra_iceentrance':
                log(f'ROOM CHANGE to {rm} at {p} - puzzle complete?!')
                save(obs,'roomchange')
                break
            if battle():
                log('battle during endgame - fleeing');flee()
            if abs(p[0]-p0[0])<1 and probe>3:
                log(f'east blocked at {p} probe{probe} - trying north/south weave')
                obs=step(env,{'up':True,'x':True},4)[0]
            if p[0]>300:
                log(f'deep east {p}')
                save(obs,'deepeast')
            if probe%6==5:
                save(obs,f'endgame{probe}')
                log(f'  endgame probe{probe} pos{p}')
        log('ENDGAME PHASE DONE - check screenshots')
        break
log('EXECEND')
sys.exit(0)
