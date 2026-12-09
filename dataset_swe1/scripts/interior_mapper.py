"""Interior maze mapper: x-walk control, fall recovery, explores north+interior. Logs reachability."""
import sys,time,json
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
LOG=open('runs/devin_swe1/interior_mapper.log','a')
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
start=time.time()
if room()=='room_tundra_icehole':restore()
log('START')
# frontier exploration: randomized x-walk directions weighted north/east, with hole avoidance not needed since control is good
# goal: map maximum north and east reach inside the maze interior
best_n={'y':999};best_e={'x':0}
import random
DIRS=[({'up':True},3),({'right':True},3),({'right':True,'up':True},2),({'down':True},1),({'left':True},1)]
while time.time()-start<2100:
    if room()=='room_tundra_icehole':
        if not restore():log('restore fail');break
        continue
    if room()!='room_tundra_iceentrance':
        if obs['state'].get('in_battle'):
            for _ in range(40):
                obs,*_=step(env,{'right':True},2)
                obs,*_=step(env,{'z':True},2)
                if not obs['state'].get('in_battle'):break
        continue
    x,y=pos()
    if y<best_n['y']:
        best_n={'y':y,'x':x};log(f'NORTH best y{y} x{x}');save(obs,f'north_y{y}')
    if x>best_e['x']:
        best_e={'x':x,'y':y};log(f'EAST best x{x} y{y}');save(obs,f'east_x{x}')
    if x>400 or y<10:
        log(f'FRONTIER BROKEN x{x} y{y}');save(obs,'frontier_broken')
    d,w=random.choices(DIRS,[dd[1] for dd in DIRS])[0]
    xw(d,random.choice([4,6]))
    if random.random()<0.02:save(obs,'mapper_cur')
json.dump({'best_n':best_n,'best_e':best_e},open('runs/devin_swe1/frontier.json','w'))
log(f'END best_n{best_n} best_e{best_e}')
sys.exit(0)
