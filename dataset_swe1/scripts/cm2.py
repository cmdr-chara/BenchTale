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
# player should be at entry snow (17,112)-ish after reset. SLIDE down the west column.
end,stt=slide('down')   # x17-20 column south
print('at',end,flush=True)
# then east on south lane
slide('right')
save(obs,'cm2_south')
# then up x80ish column
slide('up')
save(obs,'cm2_up1')
print('after up1',pos(),flush=True)
# re-press up to continue
slide('up')
save(obs,'cm2_up2')
print('after up2',pos(),flush=True)
slide('up')
save(obs,'cm2_up3')
print('after up3',pos(),flush=True)
# north lane east
slide('right')
save(obs,'cm2_ne')
print('done',pos(),room())
