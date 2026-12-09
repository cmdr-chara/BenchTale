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
# from (38,130) area: get to y163 lane then east to x80-82 then UP x82 - THE TEST
slide('down')   # x38 down to y163ish
slide('right')  # y163 east to x80-82
slide('up')     # x80-82 column north - flips?
save(obs,'x82up_verify')
slide('right')  # north lane east partial - capture more
save(obs,'x82up_ne')
print('done',pos(),room())
