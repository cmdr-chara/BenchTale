import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import clear_dialogue,mv,wait_room
from retrace_to_knight import post_madjick_to_knight

def main():
    drv.attach();precise.rel()
    print('start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),flush=True)
    if drv.st().get('room_name')=='room_fire_precore':
        clear_dialogue('room_fire_precore')
        for kind,val in [('x',150),('y',250),('y',120),('y',65)]:
            if drv.st().get('room_name')!='room_fire_precore':break
            r=mv(kind,val,8)
            if r=='dead':return False
        time.sleep(.2);wait_room('room_fire_core1',3)
    if drv.st().get('room_name')=='room_fire_core1':
        clear_dialogue('room_fire_core1')
        for kind,val in [('y',157),('x',35),('y',82),('y',45)]:
            if drv.st().get('room_name')!='room_fire_core1':break
            r=mv(kind,val,10)
            if r=='dead':return False
    precise.rel();time.sleep(.7)
    print('prepost',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'ib',drv.ib(),flush=True)
    if drv.st().get('room_name')!='room_fire_core3':return False
    ok=post_madjick_to_knight()
    print('FINAL continue knight',ok,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'ib',drv.ib(),'kills',drv.st().get('kills'),flush=True)
    return ok
if __name__=='__main__':main()
