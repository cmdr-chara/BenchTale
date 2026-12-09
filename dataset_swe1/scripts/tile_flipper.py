"""Flip ice tiles: x-walk sweep pattern across the ice field, then monitor room for changes."""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
LOG=open('runs/devin_swe1/tile_flipper.log','a')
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
log('START tile sweep')
# serpentine sweep: lanes y30..190 step 16, east-west alternating, x-walk throughout
lanes=list(range(30,195,16))
li=0
sweep_dir=1
while time.time()-start<2100 and li<len(lanes):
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
    ty=lanes[li]
    x,y=pos()
    # get to lane ty and x60 start
    if abs(y-ty)>5:
        xw({'up':True} if y>ty else {'down':True},4);continue
    # sweep across
    done=False
    for s in range(150):
        if room()!='room_tundra_iceentrance':break
        x,y=pos()
        if sweep_dir==1 and x>=270:done=True;break
        if sweep_dir==-1 and x<=60:done=True;break
        keys={'right':True} if sweep_dir==1 else {'left':True}
        if y<ty-4:keys={**keys,'down':True}
        elif y>ty+4:keys={**keys,'up':True}
        xw(keys,4)
    log(f'lane {ty} swept dir{sweep_dir} pos{pos()}')
    save(obs,f'sweep_{ty}')
    li+=1;sweep_dir*=-1
log('SWEEP DONE - checking void edge')
save(obs,'post_sweep_edge')
log(f'END {pos()} {room()}')
sys.exit(0)
