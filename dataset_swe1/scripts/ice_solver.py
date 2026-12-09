"""Autonomous ice maze crosser with hole memory."""
import sys, json, os, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save

HOLES_FILE='runs/devin_swe1/holes.json'
LOG=open('runs/devin_swe1/ice_solver.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush()
    print(m,flush=True)

holes=set()
if os.path.exists(HOLES_FILE):
    holes=set(tuple(h) for h in json.load(open(HOLES_FILE)))

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def pos():return obs['state'].get('px'),obs['state'].get('py')
def room():return obs['state'].get('room_name')
def go(keys,frames,settle=2):
    global obs
    obs,*_=step(env,keys,frames)
    for j in range(settle):
        obs,*_=step(env,{},2)
    return pos()

def restore():
    """loop back from icehole to iceentrance"""
    for i in range(30):
        if room()!='room_tundra_icehole':return True
        if pos()[0]>28:go({'left':True},8)
        else:break
    for i in range(25):
        if room()!='room_tundra_icehole':return True
        go({'up':True},10)
    return room()=='room_tundra_iceentrance'

def record_hole(x,y):
    holes.add((round(x/10)*10,round(y/10)*10))
    json.dump(list(holes),open(HOLES_FILE,'w'))
    log(f'HOLE recorded near {x},{y} - total {len(holes)}')

def near_hole(x,y):
    for hx,hy in holes:
        if abs(hx-x)<20 and abs(hy-y)<20:return True
    return False

# main loop: try to push east, weaving; on fall record hole and retry
start=time.time()
max_x=0
for attempt in range(200):
    if time.time()-start>1500:
        log('TIME BUDGET END');break
    if room()=='room_tundra_icehole':
        # we fell - the last position before fall is approximate hole
        if not restore():
            log('restore failed');break
        continue
    if room()!='room_tundra_iceentrance':
        log(f'unexpected room {room()}');break
    x,y=pos()
    if x>max_x:
        max_x=x;log(f'new max x {x} y{y}')
    if x>700:
        log('CROSSED x700!');save(obs,'crossed');break
    # strategy: bias east; avoid known holes by steering north/south
    danger=near_hole(x+25,y)
    keys={'right':True}
    if danger:
        # steer away: alternate north/south by attempt parity
        keys={'up':True} if attempt%2==0 else {'down':True}
        log(f'avoiding hole at {x},{y}')
    before=pos()
    go(keys,5)
    after=pos()
    if room()=='room_tundra_icehole':
        record_hole(before[0]+20,before[1])
    save(obs,'solver_cur')
json.dump(list(holes),open(HOLES_FILE,'w'))
log(f'END max_x={max_x} pos={pos()} room={room()}')
sys.exit(0)
