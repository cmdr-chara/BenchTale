import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import clear_dialogue,mv,wait_room
from retrace_to_knight import hotel_to_core_left,post_madjick_to_knight

def log(*a):print(*a,flush=True)

def after_knight_to_laser():
    # Knight exit leaves us in freebattle. Clear any phone/text, go back south,
    # then use core5's east corridor into laserfun.
    for _ in range(3):corenav.handle_blockers();time.sleep(.15)
    log('after knight chain state',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    if drv.st().get('room_name')!='room_fire_core_freebattle':
        # sometimes victory already leaves control in freebattle doorway; tolerate core5 too
        if drv.st().get('room_name')!='room_fire_core5':return False
    if drv.st().get('room_name')=='room_fire_core_freebattle':
        clear_dialogue('room_fire_core_freebattle',25)
        mv('x',150,7)
        precise.setdir(0,1);time.sleep(1.8);precise.rel();time.sleep(.4)
        wait_room('room_fire_core5',3)
    log('core5 return',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    if drv.st().get('room_name')!='room_fire_core5':return False
    clear_dialogue('room_fire_core5',15)
    mv('y',120,7)
    mv('x',285,10)
    precise.setdir(1,0);time.sleep(1.8);precise.rel();time.sleep(.4)
    wait_room('room_fire_core_laserfun',3)
    log('laserfun entry',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    if drv.st().get('room_name')!='room_fire_core_laserfun':return False
    # entry lane must be y104-120; y100 is blocked by the raised lip.
    mv('y',112,6)
    # trigger/clear first Alphys laser phone call near x206, then stop at x245.
    for tx in [206,245]:
        r=mv('x',tx,9);log('laser align',tx,r,drv.pos(),'hp',drv.st().get('hp'),'inter',drv.st().get('interact'))
        if drv.st().get('dialogue') or drv.st().get('interact'):
            s=drv.st();log('laser phone msg',repr(s.get('msg'))[:1000])
            clear_dialogue('room_fire_core_laserfun',35)
    log('LASER READY',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'kills',drv.st().get('kills'))
    return True

def main():
    drv.attach();log('start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
    ok=hotel_to_core_left();log('phase1',ok,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
    if not ok:return False
    ok=post_madjick_to_knight();log('phase2 knighttrigger/solve',ok,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'))
    if not ok:return False
    # post_madjick_to_knight invokes the battle solver through corenav; once returned, continue
    ok=after_knight_to_laser();log('FINAL laser ready',ok,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'kills',drv.st().get('kills'))
    return ok
if __name__=='__main__':main()
