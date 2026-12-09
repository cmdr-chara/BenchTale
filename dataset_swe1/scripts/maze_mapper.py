"""Systematic maze mapper: explore iceentrance, track max east progress, holes, and key landmarks.
Strategy: exploit snow control where possible, committed slides on ice, hole memory, auto-restore."""
import sys, json, os, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save

LOG=open('runs/devin_swe1/maze_mapper.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

HOLES_FILE='runs/devin_swe1/holes.json'
holes=set(tuple(h) for h in json.load(open(HOLES_FILE))) if os.path.exists(HOLES_FILE) else set()
VISIT_FILE='runs/devin_swe1/visited.json'
visited=set(tuple(v) for v in json.load(open(VISIT_FILE))) if os.path.exists(VISIT_FILE) else set()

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
    for i in range(30):
        if room()!='room_tundra_icehole':break
        if pos()[0]>28:go({'left':True},8)
        else:break
    for i in range(25):
        if room()!='room_tundra_icehole':break
        go({'up':True},10)
    return room()=='room_tundra_iceentrance'

def q(x,y):return (round(x/15)*15,round(y/15)*15)

start=time.time()
max_x=0
falls=0
if room()=='room_tundra_icehole':restore()
log(f'START pos={pos()} room={room()}')

# Phase 1: go to north lane y97 on west strip (snow, controllable)
# Phase 2: east push with fine steps; log everything; on fall, record and retry with variation
for cycle in range(60):
    if time.time()-start>2000:log('TIME END');break
    r=room()
    if r=='room_tundra_icehole':
        falls+=1
        if not restore():log('restore fail');break
        continue
    if r!='room_tundra_iceentrance':
        log(f'other room {r} - cutscene/battle?')
        st=obs['state']
        if st.get('in_battle'):
            log('IN BATTLE - attempting flee')
            # mash right to mercy then z - crude
            for _ in range(30):
                obs,*_=step(env,{'right':True},2)
                obs,*_=step(env,{'z':True},2)
                if not obs['state'].get('in_battle'):break
        continue
    x,y=pos()
    visited.add(q(x,y))
    if x>max_x:
        max_x=x;log(f'new max x {x} at y{y}');save(obs,f'maxx_{x}')
    if x>600:
        log('CROSSED!');save(obs,'CROSSED');break
    # movement policy: if on west strip x<50, go to y97 first then east
    if x<50:
        if y>100:go({'up':True},6)
        elif y<94:go({'down':True},6)
        else:go({'right':True},6)
        continue
    # in the maze: east bias with hole avoidance and lane variation per cycle
    before=pos()
    lane_offset=(cycle%5-2)*12  # -24..+24 lane variation
    keys={'right':True}
    if lane_offset<0:keys={'right':True,'up':True}
    elif lane_offset>0:keys={'right':True,'down':True}
    go(keys,5)
    after=pos()
    if room()=='room_tundra_icehole':
        hx,hy=before[0]+15,before[1]
        holes.add(q(hx,hy))
        json.dump(list(holes),open(HOLES_FILE,'w'))
        log(f'FELL from {before} hole~{hx},{hy} total holes {len(holes)}')
    if cycle%10==0:
        json.dump(list(visited),open(VISIT_FILE,'w'))
        log(f'cycle {cycle} pos{pos()} max_x{max_x} falls{falls}')
json.dump(list(visited),open(VISIT_FILE,'w'))
json.dump(list(holes),open(HOLES_FILE,'w'))
log(f'END max_x={max_x} falls={falls} pos={pos()} room={room()}')
sys.exit(0)
