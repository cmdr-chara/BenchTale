import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import hotel_to_core_left,clear_dialogue,mv,wait_room

def log(*a):print(*a,flush=True)
def diag_hold(dx,dy,seconds=3.0,stop_x=None):
    precise.rel();precise.focus();precise.setdir(dx,dy);t0=time.time()
    while time.time()-t0<seconds:
        if drv.ib():break
        p=drv.pos()
        if stop_x is not None and p[0] is not None and ((dx>0 and p[0]>=stop_x) or (dx<0 and p[0]<=stop_x)):break
        time.sleep(.04)
    precise.rel();time.sleep(.15)

def post_madjick_to_knight():
    # core3: clear Alphys reaction then straight north to core4
    wait_room('room_fire_core3',3)
    log('post-madjick state',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    clear_dialogue('room_fire_core3')
    for yy in [220,170,120,80,40]:
        if drv.st().get('room_name')!='room_fire_core3':break
        r=mv('y',yy,9)
        if r=='dead':return False
    precise.rel();time.sleep(.4);wait_room('room_fire_core4',3)
    log('core4 entry',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    if drv.st().get('room_name')!='room_fire_core4':return False
    # reach wall switch at right end of entry ledge
    r=mv('x',260,15);log('switch align x',r,drv.pos())
    mv('y',81,5)
    # Stand a safe body-width left of the beam, below the wall switch, with
    # the final movement upward so Frisk faces the button.  The switch event
    # needs several spaced z presses; do not nudge rightward into the beam.
    mv('x',248,5)
    mv('y',84,4)
    mv('y',81,4)
    evaded=False
    for attempt in range(9):
        s=drv.st()
        # Once the switch cutscene starts, step down out of the horizontal scan row.
        # Movement appears input-locked for part of the event, but when it is not
        # locked this avoids the otherwise repeated 6HP beam overlap.
        if s.get('interact')==3:
            # The scan hazard enters room_fastbattle. Use the color-wall dodger
            # rather than z-mashing or stationary waiting through the penalty.
            if not evaded:
                try:
                    import laserfast
                    laserfast.dodge_colorwall(maxt=10)
                except Exception as e:log('colorwall err',type(e).__name__,e)
                evaded=True
            time.sleep(.15)
        else:
            drv.tap('z',.32);time.sleep(.12)
        s=drv.st()
        log('switch z attempt',attempt,drv.pos(),'inter',s.get('interact'),'hp',s.get('hp'))
        if attempt>=2 and not s.get('interact') and not s.get('dialogue'):
            break
    log('after switch',drv.pos(),'hp',drv.st().get('hp'))
    # go down the now-open east shaft, then diagonal up-right around the wall lip
    mv('x',260,6);mv('y',129,8)
    diag_hold(1,-1,3.0,stop_x=430)
    log('after diag',drv.pos(),'hp',drv.st().get('hp'))
    # continue long east corridor until core5 transition
    r=mv('x',655,18);log('east r',r,drv.st().get('room_name'),drv.pos())
    precise.rel();time.sleep(.5);wait_room('room_fire_core5',3)
    log('core5 entry',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    if drv.st().get('room_name')!='room_fire_core5':return False
    clear_dialogue('room_fire_core5')
    # narrow left edge of north shaft, then shift right into actual north exit
    for kind,val in [('x',140),('y',35),('y',10),('y',1),('x',150)]:
        if drv.st().get('room_name')!='room_fire_core5':break
        r=mv(kind,val,8)
        if r=='dead':return False
    # push north into freebattle room / immediate bg60
    precise.setdir(0,-1);time.sleep(.5);precise.rel();time.sleep(.8)
    log('after north push',drv.st().get('room_name'),drv.pos(),'ib',drv.ib(),'hp',drv.st().get('hp'))
    # The bg60 trigger often starts a beat after the room transition. Wait and
    # keep light north pressure instead of declaring success in the doorway.
    for i in range(14):
        if drv.ib():
            return corenav.handle_blockers()!='battle_dead'
        precise.setdir(0,-1);time.sleep(.10);precise.rel();time.sleep(.18)
        if i%4==3:log('waiting knight trigger',drv.st().get('room_name'),drv.pos(),'ib',drv.ib(),'hp',drv.st().get('hp'))
    if drv.ib():
        return corenav.handle_blockers()!='battle_dead'
    return True

def main():
    drv.attach()
    ok=hotel_to_core_left()
    log('hotel_to_core_left ret',ok,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    if not ok:return False
    ok=post_madjick_to_knight()
    log('FINAL retrace knight',ok,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'ib',drv.ib(),'kills',drv.st().get('kills'))
    return ok
if __name__=='__main__':main()
