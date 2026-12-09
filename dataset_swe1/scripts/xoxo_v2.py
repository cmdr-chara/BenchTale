"""Victory executor v2 - completion-test iteration with NE walking control.
Binary feedback: room change (not icehole) = victory; fall/reset = incomplete.
Variant system cycles tile6-flip approaches."""
import sys, json, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np

LOG=open('runs/devin_swe1/xoxo_v2.log','w')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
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
def settle(maxpoll=60):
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
def restore():
    global obs
    for i in range(120):
        if room()!='room_tundra_icehole':break
        p0=pos()
        obs=step(env,{'up':True},10)[0]
        if pos()==p0:
            obs=step(env,{'left':True},10)[0]
            if pos()==p0:obs=step(env,{'right':True},10)[0]
def exit_west():
    global obs
    for i in range(200):
        if room()!='room_tundra_iceentrance':return True
        if battle():flee();return False
        x,y=pos()
        keys={'left':True}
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
def reset_board():
    if room()=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()=='room_tundra_lesserdog':reenter()
    return room()=='room_tundra_iceentrance'
def walkpress(d,frames):
    global obs
    obs=step(env,{d:True},frames)[0]
    for j in range(3):obs=step(env,{},2)[0]
def walkstep(d,px_target):
    """walk direction d until coordinate moves px_target or blocked. returns new pos"""
    global obs
    p0=pos()
    axis=0 if d in('left','right') else 1
    for _ in range(12):
        walkpress(d,3)
        p=pos()
        if room()!='room_tundra_iceentrance':return p
        moved=abs(p[axis]-p0[axis])
        if moved>=px_target:return p
        if p==p0 and moved==0:
            # stuck - one more try then give up
            walkpress(d,3)
            if pos()==p0:return pos()
    return pos()

def walk_to(tx,ty,tol=2,maxit=400):
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dy)>tol and (abs(dy)>=abs(dx) or abs(dx)<=tol):keys['down' if dy>0 else 'up']=True
        elif abs(dx)>tol:keys['right' if dx>0 else 'left']=True
        if not keys:return True
        obs=step(env,keys,2)[0]
        for j in range(3):obs=step(env,{},2)[0]
    return False

log(f'V2 start room{room()} pos{pos()}')
SEQ=['up','right','left','up','left','right','up','right']
EXP=[(20,82),(161,82),(38,82),(38,52),(20,52),(80,52),(80,19),(242,19)]
TAIL=['left','left','left','up','right','right','up','left','down','right']
# after NE: down x240, then west x3, up, east east, up, west, down, east-end
deadline=time.time()+3600
attempt=0
variant=4
t1fix=0
while time.time()<deadline:
    attempt+=1
    t1fix=3 if variant>=4 else 0
    log(f'=== ATTEMPT {attempt} variant{variant} t1fix{t1fix} t6mode{variant%4} ===')
    if not reset_board():
        log(f'reset fail room{room()}');time.sleep(1);continue
    wk=walk_to(17,112)
    log(f'entry walk {wk} pos{pos()}')
    if not wk:continue
    # entry chain to NE
    ok=True
    for si,(d,exp) in enumerate(zip(SEQ,EXP)):
        p0=pos()
        end,stt=slide(d)
        if stt!='rest':
            log(f'  s{si} {d} {p0}->{end} [{stt}] abort');ok=False;break
        dev=((end[0]-exp[0])**2+(end[1]-exp[1])**2)**0.5
        log(f'  s{si} {d} {p0}->{end} dev{dev:.0f}')
        if dev>16:log('  dev abort');ok=False;break
        if si==5 and t1fix:
            log('  tile1 walkfix: crossing island east')
            for _w in range(t1fix):walkpress('right',2)
            log(f'  after t1walk {pos()}')
    if not ok:continue
    log(f'at NE {pos()} - tile6 walk fix v{variant}')
    save(obs,'ne_reached')
    # TILE6 FIX variants - all start at (242,19ish) walkable NE
    t6mode=variant%4
    if t6mode==0:
        for _ in range(3):walkpress('up',2)
        log(f'  after walkN {pos()}')
    elif t6mode==1:
        for _ in range(4):walkpress('down',2)
        log(f'  after walkS {pos()}')
    elif t6mode==2:
        for _ in range(3):walkpress('down',2)
        for _ in range(3):walkpress('left',2)
        log(f'  after walkSW {pos()}')
    elif t6mode==3:
        # no walking at all - baseline
        log(f'  no t6 walk (baseline)')
    # now slide/walk down the east column
    end,stt=slide('down')
    log(f'  eastcol down -> {end} [{stt}]')
    if stt!='rest':continue
    # continue TAIL: west lanes + mid tiles
    for ti,d in enumerate(TAIL):
        p0=pos()
        end,stt=slide(d)
        log(f'  t{ti} {d} {p0}->{end} [{stt}]')
        if stt!='rest':ok=False;break
        if ti==2:
            save(obs,'vantage')
        if ti==6:
            save(obs,'northcheck')
            try:
                from tscan import scan as _ts
                _out,_c,_off=_ts(np.array(obs['screen']))
                log(f'  VANTAGE scan: '+''.join(_out.get(i,'.') for i in range(12))+f' off{_off}')
            except Exception as e:log(f'  scan err {e}')
    if not ok:continue
    log('SEQUENCE COMPLETE - east crossing')
    save(obs,'v2complete')
    # crossing with victory detection
    obs=step(env,{'right':True},1)[0]
    outcome=None
    for f in range(200):
        obs=step(env,{'right':True},3)[0]
        p=pos();r=room()
        if r!='room_tundra_iceentrance':
            outcome=('room',r,p,f);break
    log(f'  crossing outcome {outcome}')
    save(obs,'v2cross')
    if outcome and outcome[1]!='room_tundra_icehole':
        log(f'*** VICTORY - room {outcome[1]} ***')
        save(obs,'v2victory')
        break
    log('incomplete or bad lane - next variant')
    variant=(variant+1)%8
log(f'V2 end room{room()} pos{pos()}')
