# immediate first-turn flee helper: MERCY -> Flee using OS keys and soul telemetry.
import sys,time,os
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
KEYS=['left','right','up','down']
def release():
    for k in KEYS:_os_key(k,False)
def key(k,sec=.07,pause=.22):
    _focus_game();_os_key(k,True);time.sleep(sec);_os_key(k,False);time.sleep(pause)
def flee_once(timeout=8):
    """Try one immediate flee. Returns 'out', 'wave', or 'still'."""
    release();t0=time.time()
    # get to command row if needed, then move heart to MERCY x=508
    while time.time()-t0<timeout:
        s=drv.st()
        if not s.get('in_battle'):return 'out'
        sx,sy=s.get('soul_x'),s.get('soul_y')
        if sx is None or sy is None:time.sleep(.06);continue
        if sy==446:
            if sx==508:break
            key('right' if sx<508 else 'left',.065,.16)
        elif sy<420:
            # already in a submenu/wave; x can back out of target/menu, not wave
            if sx in (64,193,353) or sy in (278,310):key('x',.06,.18)
            else:return 'wave'
        else:key('z',.06,.2)
    else:return 'still'
    key('z',.065,.35)
    # mercy submenu: Spare row 278, Flee row 310
    t1=time.time()
    while time.time()-t1<3:
        s=drv.st();sx,sy=s.get('soul_x'),s.get('soul_y')
        if not s.get('in_battle'):return 'out'
        if sx==64 and sy==310:break
        if sx==64 and sy==278:key('down',.06,.16)
        elif sx==64 and sy is not None and sy<420:key('down' if sy<310 else 'up',.06,.16)
        else:time.sleep(.05)
    key('z',.065,.7)
    t2=time.time()
    while time.time()-t2<2.5:
        s=drv.st()
        if not s.get('in_battle'):return 'out'
        sx,sy=s.get('soul_x'),s.get('soul_y')
        if sx is not None and sy is not None and 150<sx<450 and 180<sy<420:return 'wave'
        if sy==446:return 'still'
        time.sleep(.08)
    return 'still' if drv.st().get('in_battle') else 'out'
def flee(maxt=35):
    res=flee_once()
    if res=='out':return True
    # fallback to older dodge/flee controller for a failed flee wave
    import rlib
    return rlib.flee2(maxt=maxt)
