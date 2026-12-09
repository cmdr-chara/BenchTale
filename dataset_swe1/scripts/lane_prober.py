"""Probe each y lane: max eastward x reachable. Definitive void map."""
import sys,time,json
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
LOG=open('runs/devin_swe1/lane_prober.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def pos():return obs['state'].get('px'),obs['state'].get('py')
def room():return obs['state'].get('room_name')
def xw(keys,frames,st=2):
    global obs
    k=dict(keys);k['x']=True
    obs,*_=step(env,k,frames)
    for j in range(st):
        obs,*_=step(env,{},2)
    return pos()
def restore():
    for i in range(30):
        if room()!='room_tundra_icehole':break
        if pos()[0]<=28:xw({'up':True},10)
        else:xw({'left':True},10)
    for i in range(25):
        if room()!='room_tundra_icehole':break
        xw({'up':True},12)
    return room()=='room_tundra_iceentrance'
results={}
if room()=='room_tundra_icehole':restore()
start=time.time()
lanes=list(range(88,200,8))
li=0
while time.time()-start<2100 and li<len(lanes)*3:
    target_y=lanes[li%len(lanes)]
    if room()=='room_tundra_icehole':
        if not restore():break
        continue
    if room()!='room_tundra_iceentrance':
        if obs['state'].get('in_battle'):
            for _ in range(40):
                obs,*_=step(env,{'right':True},2)
                obs,*_=step(env,{'z':True},2)
                if not obs['state'].get('in_battle'):break
        continue
    x,y=pos()
    # navigate to west strip x<50 first
    if x>55:
        xw({'left':True},6);continue
    # then to target lane
    if abs(y-target_y)>4:
        xw({'up':True} if y>target_y else {'down':True},5);continue
    # probe east with discipline
    mx=x
    for step_i in range(120):
        if room()!='room_tundra_iceentrance':break
        x,y=pos()
        mx=max(mx,x)
        if x>340:
            log(f'LANE {target_y} DEEP x{x}!');save(obs,f'lane{target_y}_deep');break
        keys={'right':True}
        if y<target_y-3:keys={'right':True,'down':True}
        elif y>target_y+3:keys={'right':True,'up':True}
        xw(keys,4)
    key=str(target_y)
    results[key]=max(results.get(key,0),mx)
    log(f'lane {target_y} max_x {mx} (best {results[key]})')
    json.dump(results,open('runs/devin_swe1/lane_results.json','w'))
    li+=1
log(f'END results {results}')
sys.exit(0)
