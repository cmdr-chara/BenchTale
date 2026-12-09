"""Randomized ice maze solver - runs long, accumulates hole knowledge, restores on falls."""
import sys, json, os, time, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
LOG=open('runs/devin_swe1/ice_random.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)
HOLES_FILE='runs/devin_swe1/holes.json'
holes=set(tuple(h) for h in json.load(open(HOLES_FILE))) if os.path.exists(HOLES_FILE) else set()
BEST_FILE='runs/devin_swe1/ice_best.json'
best=json.load(open(BEST_FILE)) if os.path.exists(BEST_FILE) else {'max_x':0,'path':[]}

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

DIRS=[{'right':True},{'right':True,'up':True},{'right':True,'down':True},{'up':True},{'down':True},{'left':True}]
start=time.time()
if room()=='room_tundra_icehole':restore()
log(f'START best={best["max_x"]}')
episodes=0
while time.time()-start<2700:
    episodes+=1
    # each episode: from restore point, navigate to y97 lane then random slide sequence, east bias
    path=[]
    for i in range(20):
        if room()!='room_tundra_iceentrance':break
        if pos()[1]<=100:break
        go({'up':True},6)
    seq=[]
    ep_max=0
    for mv in range(40):
        r=room()
        if r=='room_tundra_icehole':
            # record hole at last pos estimate
            if seq:
                lx,ly=seq[-1][1],seq[-1][2]
                holes.add((round(lx/15)*15,round(ly/15)*15))
                json.dump(list(holes),open(HOLES_FILE,'w'))
            break
        if r!='room_tundra_iceentrance':
            # battle? try flee crude
            if obs['state'].get('in_battle'):
                for _ in range(40):
                    obs,*_=step(env,{'right':True},2)
                    obs,*_=step(env,{'z':True},2)
                    if not obs['state'].get('in_battle'):break
            continue
        x,y=pos()
        ep_max=max(ep_max,x)
        if x>best['max_x']:
            best['max_x']=x;best['path']=[s[0] for s in seq]
            json.dump(best,open(BEST_FILE,'w'))
            log(f'NEW BEST x{x} y{y} ep{episodes}')
            save(obs,f'best_{x}')
        if x>900:
            log('REACHED DOOR ZONE x900+!!');save(obs,'DOORZONE')
        # choose direction: east bias, avoid holes ahead
        weights=[5,2,2,1,1,1]
        for _ in range(6):
            idx=random.choices(range(len(DIRS)),weights)[0]
            d=DIRS[idx]
            # predict next pos roughly
            nx=x+(15 if 'right' in d else -15 if 'left' in d else 0)
            ny=y+(15 if 'down' in d else -15 if 'up' in d else 0)
            if not any(abs(hx-nx)<20 and abs(hy-ny)<20 for hx,hy in holes):
                break
        before=pos()
        go(d,random.choice([4,6,8]))
        seq.append((str(d),before[0],before[1]))
    if ep_max>400:
        log(f'ep{episodes} max{ep_max} - deep penetration')
    if episodes%5==0:
        log(f'ep{episodes} best{best["max_x"]} holes{len(holes)} cur{pos()}')
    if room()=='room_tundra_icehole':
        if not restore():log('restore fail');break
log(f'END episodes{episodes} best{best["max_x"]}')
sys.exit(0)
