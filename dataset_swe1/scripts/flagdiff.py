import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=False)
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def flags():
    return [int(x) for x in obs['state']['flags_csv'].rstrip(',').split(',')]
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
    return end,stt
def restore():
    global obs
    for i in range(120):
        if room()!='room_tundra_icehole':break
        p0=pos()
        obs=step(env,{'up':True},10)[0]
        if pos()==p0:
            obs=step(env,{'left':True},10)[0]
            if pos()==p0:obs=step(env,{'right':True},10)[0]
def exit_west():
    global obs
    for i in range(200):
        if room()!='room_tundra_iceentrance':return True
        x,y=pos()
        keys={'left':True}
        if y<115:keys['down']=True
        elif y>130:keys['up']=True
        obs=step(env,keys,4)[0]
        for j in range(4):obs=step(env,{},2)[0]
    return False
def reenter():
    global obs
    for i in range(150):
        if room()!='room_tundra_lesserdog':break
        x,y=pos()
        keys={'right':True}
        if y<126:keys['down']=True
        elif y>136:keys['up']=True
        obs=step(env,keys,6)[0]
    return room()=='room_tundra_iceentrance'
def reset_board():
    if room()=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()=='room_tundra_lesserdog':reenter()
    return room()=='room_tundra_iceentrance'
def diff(a,b,tag):
    ds=[(i,a[i] if i<len(a) else None,b[i] if i<len(b) else None) for i in range(max(len(a),len(b))) if (a[i] if i<len(a) else None)!=(b[i] if i<len(b) else None)]
    print(f'DIFF {tag}: '+str(ds),flush=True)
    return ds
print('at',pos(),room(),flush=True)
reset_board()
print('reset done',pos(),flush=True)
f0=flags()
print('baseline len',len(f0),flush=True)
# flip t2
slide('up');slide('right')
print('after y82east',pos(),flush=True)
f1=flags()
diff(f0,f1,'baseline->t2flip')
# slide back west (reflip?)
slide('left')
f2=flags()
diff(f1,f2,'westback')
diff(f0,f2,'baseline->westback')
# continue chain: up x38 partial
slide('up');slide('left');slide('right')
f3=flags()
diff(f2,f3,'to(80,52)')
print('pos',pos(),flush=True)
slide('up')
f4=flags()
diff(f3,f4,'x80up')
print('pos',pos(),flush=True)
# IMPORTANT: now touch east edge test - slide right north lane then down x240
slide('right')
f5=flags()
diff(f4,f5,'northlane-east')
print('pos',pos(),flush=True)
slide('down')
f6=flags()
diff(f5,f6,'x240down')
print('pos',pos(),flush=True)
print('flags now:',','.join(map(str,f6[:60])))
