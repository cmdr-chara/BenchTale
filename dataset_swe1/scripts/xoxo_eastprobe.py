"""East-side geography probe: measure slide outcomes in the east half of the field.
Board state irrelevant - pure physics measurement. Log every edge outcome."""
import sys, json, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step

LOG=open('runs/devin_swe1/xoxo_eastprobe.log','w')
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
    p0=pos()
    obs=step(env,{d:True},12)[0]
    end,stt=settle()
    log(f'  EDGE {p0} {d} -> {end} [{stt}] room={room()}')
    return end,stt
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

log(f'PROBE START room{room()} pos{pos()}')
# get into iceentrance if needed
if room()=='room_tundra_icehole':
    restore()
log(f'at room{room()} pos{pos()}')
# navigate to entry lane: walk along west snow to y163-ish then slide east -> x240 y163 lane
# west strip snow walk: press down/left as needed; x~17-21
# simple: walk to (17,163) using single-axis taps with settle
def walk_to(tx,ty,tol=3,maxit=300):
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        if battle():flee();return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dx)>tol and abs(dx)>=abs(dy):
            keys['right' if dx>0 else 'left']=True
        elif abs(dy)>tol:
            keys['down' if dy>0 else 'up']=True
        if not keys:return True
        obs=step(env,keys,2)[0]
        for j in range(3):obs=step(env,{},2)[0]
    return False

if room()=='room_tundra_iceentrance':
    # walk west wall south to y160
    ok=walk_to(17,160)
    log(f'walk1 {ok} pos{pos()}')
    # slide east on south lane
    slide('right')  # expect x~241 y163ish
    # now probe systematically from wherever we are
    # PROBE SEQUENCE: from east edge, explore north/east side lanes
    probes=['up','left','right','down','up','left','right','up','down','right','left','right']
    for d in probes:
        if room()!='room_tundra_iceentrance':
            log('left iceentrance - restoring')
            if room()=='room_tundra_icehole':
                restore()
            if room()!='room_tundra_iceentrance':
                log(f'cannot restore, room {room()} - stopping')
                break
            walk_to(17,160)
            slide('right')
            continue
        end,stt=slide(d)
        if stt!='rest':
            time.sleep(0.3)
log(f'PROBE END room{room()} pos{pos()}')
