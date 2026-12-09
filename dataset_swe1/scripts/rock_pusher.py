"""Patient rock pusher: push-retreat cycles with fall recovery. Runs unattended."""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
LOG=open('runs/devin_swe1/rock_pusher.log','a')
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
def approach():
    # go to lane y91-94 then east to x~240 (west of rock)
    for i in range(30):
        if pos()[1]<=94:break
        if room()!='room_tundra_iceentrance':return False
        xw({'up':True},5)
    for i in range(90):
        x,y=pos()
        if room()!='room_tundra_iceentrance':return False
        if x>=242:break
        keys={'right':True}
        if y<91:keys={'right':True,'down':True}
        elif y>96:keys={'right':True,'up':True}
        xw(keys,4)
    return room()=='room_tundra_iceentrance'
start=time.time()
if room()=='room_tundra_icehole':restore()
log(f'START {pos()}')
cycles=0
maxx=0
while time.time()-start<2400:
    cycles+=1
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
    if x>maxx:maxx=x;log(f'maxx {x} y{y} cyc{cycles}');save(obs,f'rp_max{x}')
    if x>395:
        log('PLATFORM CROSSED!!!');save(obs,'CROSSED_PLATFORM');break
    if x<240:
        if not approach():
            log(f'fell during approach cyc{cycles}')
            continue
    else:
        # at rock: push east 3 frames then retreat west 3 frames
        xw({'right':True},3)
        if room()!='room_tundra_iceentrance':
            log(f'fell mid-push at x{x} cyc{cycles}')
            continue
        xw({'left':True},3)
    if cycles%20==0:log(f'cyc{cycles} pos{pos()} maxx{maxx}')
log(f'END maxx{maxx} pos{pos()} room{room()}')
sys.exit(0)
