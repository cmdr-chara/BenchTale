"""XOXO winning executor - fixed exact-once plan reserving tile3, endgame island crossing.
Plan: 17 slides covering all tiles except 3, ending (120,108).
Endgame: slide right to tile3 island (156,108), walk east across it (flips tile3 = last),
continue onto ice sliding east through middle lane into east trigger zone.
Deterministic physics - position-verify each slide, retry on falls (free resets)."""
import sys, json, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save

LOG=open('runs/devin_swe1/xoxo_win.log','w')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

# exact-once plan: (node, dir, expected_end) - all tiles except 3
PLAN=[
 ((24,84),'right',(156,84)),
 ((156,84),'left',(36,84)),
 ((36,84),'up',(36,48)),
 ((36,48),'left',(24,48)),
 ((24,48),'right',(84,48)),
 ((84,48),'up',(84,12)),
 ((84,12),'right',(240,12)),
 ((240,12),'down',(240,168)),
 ((240,168),'left',(84,168)),
 ((84,168),'left',(36,168)),
 ((36,168),'left',(24,168)),
 ((24,168),'up',(24,132)),
 ((24,132),'right',(120,132)),
 ((120,132),'right',(204,132)),
 ((204,132),'up',(204,48)),
 ((204,48),'left',(120,48)),
 ((120,48),'down',(120,108)),
]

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
def walk_to(tx,ty,tol=2,maxit=500):
    """single-axis exact walk on snow - deterministic 3px/frame"""
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        if battle():flee();return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dy)>tol and (abs(dy)>=abs(dx) or abs(dx)<=tol):
            keys['down' if dy>0 else 'up']=True
        elif abs(dx)>tol:
            keys['right' if dx>0 else 'left']=True
        if not keys:return True
        obs=step(env,keys,2)[0]
        for j in range(3):obs=step(env,{},2)[0]
    return False

log(f'WINEXEC start room{room()} pos{pos()}')
deadline=time.time()+2400
attempt=0
while time.time()<deadline:
    attempt+=1
    log(f'=== ATTEMPT {attempt} ===')
    if not reset_board():
        log(f'reset failed room{room()} - retrying');time.sleep(1);continue
    log(f'reset done pos{pos()} - walking to entry (20,84)')
    # walk on west snow strip to y84. x target small (~17-20) to stay on snow
    if not walk_to(18,84):
        log('walk to entry failed');continue
    # step east onto ice holding right: slide begins. first plan edge expects start (24,84)
    # the slide-entry IS the first edge: pressing right enters ice and slides east on y84 lane
    log('at entry - executing plan')
    ok=True
    for si,(node,d,exp) in enumerate(PLAN):
        p0=pos()
        end,stt=slide(d)
        if stt!='rest':
            log(f'  s{si} {d} {p0}->{end} [{stt}] LEFT/FELL - abort')
            ok=False;break
        dev=((end[0]-exp[0])**2+(end[1]-exp[1])**2)**0.5
        log(f'  s{si} {d} {p0}->{end} exp{exp} dev{dev:.0f}')
        if dev>14:
            log(f'  DEVIATION too large - abort attempt')
            ok=False;break
    if not ok:continue
    log('PLAN COMPLETE - all tiles except 3 red. ENDGAME: cross tile3 island east')
    save(obs,'plancomplete')
    # slide right to tile3 island west edge
    end,stt=slide('right')
    log(f'  island approach -> {end} [{stt}]')
    if stt!='rest':continue
    # hold right: walk across island (flips tile3), then slide east off island
    p0=pos()
    obs=step(env,{'right':True},30)[0]
    end,stt=settle()
    log(f'  ISLAND CROSSING {p0} -> {end} [{stt}] room{room()}')
    save(obs,'aftercross')
    r=room()
    if r!='room_tundra_iceentrance' and r!='room_tundra_icehole':
        log(f'*** ROOM CHANGE to {r} - VICTORY? ***')
        save(obs,'victory')
        break
    if r=='room_tundra_icehole':
        log('fell during crossing - board reset, retry')
        continue
    # still in iceentrance - check if trigger fired or need further east
    # probe further east carefully
    for probe in range(6):
        p0=pos()
        end,stt=slide('right')
        log(f'  eastprobe{probe} {p0}->{end} [{stt}] {room()}')
        if room() not in ('room_tundra_iceentrance','room_tundra_icehole'):
            log(f'*** ROOM CHANGE to {room()} - VICTORY? ***')
            save(obs,'victory')
            break
        if stt!='rest':break
    else:
        pass
    if room() not in ('room_tundra_iceentrance','room_tundra_icehole'):
        break
    log('endgame incomplete - resetting for next attempt')
log(f'WINEXEC end room{room()} pos{pos()}')
