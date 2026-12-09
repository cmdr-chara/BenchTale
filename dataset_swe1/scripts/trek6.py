import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    # robust flee: loop until out of battle, x-cancel first each time to reset submenu state
    for _ in range(40):
        rn=drv.st().get('room_name')
        if rn!='room_battle':return True
        drv.tap('z',0.15);time.sleep(0.25)  # advance any text
        drv.tap('x',0.08);time.sleep(0.1)   # cancel submenus
        drv.osk('right',0.05);drv.osk('right',0.05);drv.osk('right',0.05)
        drv.tap('z',0.12);time.sleep(0.2)   # open mercy
        drv.osk('down',0.06)
        drv.tap('z',0.12);time.sleep(0.5)   # select flee
    return False
def navstep(tx,ty,maxi=300,band=None):
    # navigate toward target with battle-robust loop
    for i in range(maxi):
        fleeif()
        x,y=drv.pos()
        if x is None:continue
        rn=drv.st().get('room_name')
        if rn not in ('room_water4','room_water_bridgepuzz1','room_water5'):
            log('ROOM CHANGE',rn,x,y);return 'roomchange'
        if abs(x-tx)<=8 and abs(y-ty)<=8:return True
        before=(x,y)
        dx=tx-x;dy=ty-y
        if abs(dx)>abs(dy)+10:
            drv.osk('right' if dx>0 else 'left',0.3)
        elif abs(dy)>10:
            drv.osk('down' if dy>0 else 'up',0.3)
        else:
            drv.osk('right' if dx>0 else 'left',0.3)
        if drv.pos()==before:
            drv.osk('down' if (i//2)%2 else 'up',0.12)
    return False
log('start',drv.pos(),drv.st().get('room_name'))
# water4 east corridor: head east along y275 to exit
r=navstep(600,275,maxi=200)
log('phase1',r,drv.pos(),drv.st().get('room_name'))
# continue east through bridgepuzz1 to water5
for i in range(300):
    fleeif()
    x,y=drv.pos()
    if x is None:continue
    rn=drv.st().get('room_name')
    if rn=='room_water5':
        log('IN WATER5',x,y);break
    before=(x,y)
    drv.osk('right',0.3)
    if drv.pos()==before:
        drv.osk('down' if (i//2)%2 else 'up',0.12)
    if i%40==0:log('trek east',x,y,rn)
log('end',drv.pos(),drv.st().get('room_name'))
