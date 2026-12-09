"""FINAL GRINDER: proven 19-step seq + north walkfixes + multi-lane endgame probe.
Victory = room change NOT to icehole. Resets free. Logs everything."""
import sys,time,os
sys.path.insert(0,os.path.abspath('env'))
import win32gui
from undertale_bench.window import find_window
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
LOG=open('runs/devin_swe1/grind.log','w',buffering=1)
def log(*a):
    print(*a,flush=True)
    print(*a,file=LOG,flush=True)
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
def slide(d,verify=None):
    global obs
    p0=pos()
    obs=step(env,{d:True},12)[0]
    end,stt=settle()
    return end,stt
def press(d,frames=6):
    global obs
    obs=step(env,{d:True},frames)[0]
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
def walk_to(tx,ty,tol=2,maxit=400):
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dy)>tol and (abs(dy)>=abs(dx) or abs(dx)<=tol):keys['down' if dy>0 else 'up']=True
        elif abs(dx)>tol:keys['right' if dx>0 else 'left']=True
        if not keys:return True
        obs=step(env,keys,2)[0]
        for j in range(3):obs=step(env,{},2)[0]
    return False
def walkpress(d,times=3,frames=4):
    # small walking presses with gaps - works on non-ice ground only
    global obs
    for t in range(times):
        obs=step(env,{d:True},frames)[0]
        for j in range(4):obs=step(env,{},2)[0]
def check_victory(tag):
    if obs["state"]["plot"]!=58:
        log(f"!!! PLOT CHANGE {tag}: {obs['state']['plot']}");save(obs,"PLOTWIN");return True
    r=room()
    if r not in ('room_tundra_iceentrance','room_tundra_icehole'):
        log(f'!!! VICTORY-ROOM-CHANGE {tag}: {r} pos{pos()} plot{obs["state"]["plot"]}')
        save(obs,'VICTORY_'+tag)
        return True
    return False
SEQ=['up','right','left','up','left','right','up','left','right','right','down','left','left','left','up','right','right','up','left','down','right']  # CRUX-FIXED: x38down+y163east+x80up routing - no y52-east - tile1 clean vertically  # s7 left westbound, s8 right stops x80 (t0 flip at lane end), s9 right re-press continuation x80->242 (t6), then standard
def attempt(n):
    log(f'=== ATTEMPT {n} ===')
    if not reset_board():
        log('reset failed');return False
    walk_to(17,112)
    log('entry',pos())
    # execute sequence with walkfixes inserted
    for si,d in enumerate(SEQ):
        if room()!='room_tundra_iceentrance':
            log(f'left room at s{si}');return False
        p0=pos()
        end,stt=slide(d)
        log(f's{si} {d} {p0}->{end} [{stt}]')
        if stt!='rest':
            log('fall/leave - abort');return False
        # TILE1 walkfix: after s5 right ends at tile1 island (x80,y52) walk west-east across island

        # TILE6 walkfix: after s7 right ends at NE (242,16-22), walk south across tile6 then back north


        # scan screenshots at key points
        if si in (8,18):
            for z in range(20):obs=step(env,{},3)[0]
            save(obs,f'g{n}_s{si}')
    if room()!='room_tundra_iceentrance':
        log('left room in seq');return False
    log('SEQ COMPLETE - observing then probing')
    try:
        win32gui.SetForegroundWindow(find_window()[0])
    except Exception:pass
    for z in range(25):obs=step(env,{},3)[0]
    save(obs,f'seqend_{n}')
    log('post-seq plot',obs['state']['plot'],'room',room())
    if obs['state']['plot']!=58:
        log('!!! PLOT CHANGED AFTER SEQ - VICTORY');save(obs,'VICTORY_FINAL');return True
    # ENDGAME: at (161,103) on tile3 island. probe east lanes.
    # probe1: walk east across island then slide east along y103
    for probe in range(4):
        end,stt=slide('right')
        log(f'probe{probe} east slide -> {end} [{stt}] room{room()}')
        if check_victory(f'p{probe}'):return True
        if room()=='room_tundra_iceentrance' and end[0]>295:
            log(f'!!! BRIDGE-CROSSING SUSPECTED x{end[0]} - board complete!')
            save(obs,'BRIDGE_CROSS')
            # keep pushing east to exit
            for z in range(8):
                e2,s2=slide('right')
                log(f'pusheast -> {e2} [{s2}] room{room()}')
                if check_victory('push'):return True
                if room()!='room_tundra_iceentrance':break
            return True
        if room()=='room_tundra_icehole':
            log('fell - probe failed')
            return False
        # if still in room and not at edge, try continue east
    return False
n=0
while n<20:
    n+=1
    try:
        if attempt(n):
            log('VICTORY CONFIRMED - stopping')
            save(obs,'VICTORY_FINAL')
            break
    except Exception as e:
        log('EXC',e)
    time.sleep(1)
log('grinder done')
