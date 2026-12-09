import sys,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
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
    print(f'slide {d}: {p0} -> {end} [{stt}]',flush=True)
    return end,stt
print('start',pos(),room(),flush=True)
slide('down')
slide('left')
save(obs,'before_x82up')
slide('up')
save(obs,'after_x82up')
print('done',pos(),room())
