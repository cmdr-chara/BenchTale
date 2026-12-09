"""VICTORY executor - exact empirical 19-step sequence + instrumented east crossing.
Sequence proven pixel-reproducible across multiple independent executions.
Endgame logs position every few frames to trace trajectory through trigger/fall."""
import sys, json, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save

LOG=open('runs/devin_swe1/xoxo_victory.log','w')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

# exact empirical slide sequence (directions only - positions verified per step)
SEQ=['up','right','left','up','left','right','up','right','down','left','left','left','up','right','right','up','left','down','right']
# expected positions from best execution (tolerance 12)
EXP=[(20,82),(161,82),(38,82),(38,49),(20,49),(80,49),(80,16),(242,16),(242,163),(80,163),(38,163),(20,163),(20,130),(122,130),(200,130),(200,46),(119,46),(119,103),(161,103)]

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
def walk_to(tx,ty,tol=2,maxit=400):
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        if battle():flee();return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dy)>tol and (abs(dy)>=abs(dx) or abs(dx)<=tol):keys['down' if dy>0 else 'up']=True
        elif abs(dx)>tol:keys['right' if dx>0 else 'left']=True
        if not keys:return True
        obs=step(env,keys,2)[0]
        for j in range(3):obs=step(env,{},2)[0]
    return False

log(f'VICTORY start room{room()} pos{pos()}')
deadline=time.time()+3000
attempt=0
while time.time()<deadline:
    attempt+=1
    log(f'=== ATTEMPT {attempt} ===')
    if not reset_board():
        log(f'reset fail room{room()}');time.sleep(1);continue
    log(f'reset done pos{pos()}')
    # entry: walk to x17-20,y112-115 area is where reset lands. first SEQ slide is 'up'
    # ensure on snow near west: walk to (18,112)
    if not walk_to(18,112):
        log('entry walk fail');continue
    ok=True
    for si,(d,exp) in enumerate(zip(SEQ,EXP)):
        p0=pos()
        end,stt=slide(d)
        if stt!='rest':
            log(f'  s{si} {d} {p0}->{end} [{stt}] LEFT - abort');ok=False;break
        dev=((end[0]-exp[0])**2+(end[1]-exp[1])**2)**0.5
        log(f'  s{si} {d} {p0}->{end} dev{dev:.0f}')
        if si in (5,6,7,8):
            save(obs,f'north_s{si}')
        if dev>14:
            log(f'  DEV>14 abort');ok=False;break
    if not ok:continue
    log('SEQUENCE COMPLETE at tile3 island - INSTRUMENTED EAST CROSSING')
    save(obs,'seqcomplete')
    # crossing: hold right, log position every 3 frames for trajectory
    obs=step(env,{'right':True},1)[0]
    traj=[]
    roomchg=None
    for f in range(160):
        obs=step(env,{'right':True},3)[0]
        p=pos();r=room()
        traj.append(p)
        if f%6==0:log(f'  cross f{f} pos{p} {r}')
        if r!='room_tundra_iceentrance':
            log(f'  ROOM -> {r} at {p} frame{f}')
            roomchg=r;break
    log(f'  trajectory: {traj[::8]}')
    save(obs,'aftercross')
    if roomchg and roomchg!='room_tundra_icehole':
        log(f'*** VICTORY - room {roomchg} ***')
        save(obs,'victory')
        break
    if roomchg=='room_tundra_icehole':
        log('crossing fell - logged trajectory, retrying')
        continue
    # still in iceentrance - slide may have ended mid-field; continue east
    log('still in field after crossing - probing further east')
    for probe in range(5):
        p0=pos()
        end,stt=slide('right')
        log(f'  probe{probe} {p0}->{end} [{stt}] {room()}')
        if room() not in ('room_tundra_iceentrance','room_tundra_icehole'):
            log(f'*** VICTORY room {room()} ***');save(obs,'victory');break
        if stt!='rest':break
    if room() not in ('room_tundra_iceentrance','room_tundra_icehole'):
        break
    log('attempt end - resetting')
log(f'VICTORY end room{room()} pos{pos()}')
