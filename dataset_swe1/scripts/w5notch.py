import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle
drv.attach()

def fleeif():
    if drv.st().get('room_name')=='room_battle':
        for _ in range(16):
            if drv.st().get('room_name')!='room_battle':break
            drv.tap('z',0.2);time.sleep(0.3)
            drv.tap('x',0.1)
            drv.osk('right',0.05);drv.osk('right',0.05);drv.osk('right',0.05)
            drv.tap('z',0.15);time.sleep(0.2)
            drv.osk('down',0.06);drv.tap('z',0.15);time.sleep(0.4)

def carrying():
    pp,cl=shuttle.scan()
    if pp[0] is None:return None
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)

def verify_carry():
    drv.steer(400,290,maxit=22)
    return carrying()

def fast_pick():
    # tight serpentine on patch core x340-425 rows 150-240
    for rnd in range(3):
        rows=list(range(150,245,9))
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry():return True
            drv.steer(342,row,maxit=20)
            for _ in range(16):
                x,y=drv.pos()
                if x is None or x>425:break
                drv.osk('right',0.09)
                drv.tap('z',0.04)
            for _ in range(16):
                x,y=drv.pos()
                if x is None or x<342:break
                drv.osk('left',0.09)
                drv.tap('z',0.04)
    return verify_carry()

def throw150():
    fleeif()
    drv.steer(340,150,maxit=30)
    for _ in range(20):
        x,y=drv.pos()
        if x is None:break
        if abs(y-150)<=1:break
        drv.osk('down' if y<150 else 'up',0.06)
    drv.osk('left',1.5)
    pos=drv.pos()
    drv.osk('left',0.25);drv.osk('left',0.05)
    if not carrying():
        print('no carry at throw',flush=True);return False
    drv.tap('z',0.3)
    time.sleep(1.0)
    drv.osk('right',0.9)
    time.sleep(0.3)
    ok=carrying()==False
    print('throw150','deployed' if ok else 'FAILED',pos,flush=True)
    return ok

for rnd in range(4):
    fleeif()
    ok=fast_pick()
    print('rnd',rnd,'pick',ok,flush=True)
    if not ok:continue
    throw150()
    # quick cross probe each time
    drv.steer(340,150,maxit=25)
    for _ in range(15):
        x,y=drv.pos()
        if y is None or abs(y-150)<=1:break
        drv.osk('down' if y<150 else 'up',0.06)
    drv.osk('left',2.0)
    b=drv.pos()
    print('probe west ->',b,flush=True)
    if b[0] and b[0]<278:
        print('BRIDGE ACTIVE! pushing west',flush=True)
        drv.osk('left',2.5)
        print('deep west',drv.pos(),flush=True)
        break
print('done',drv.pos(),drv.st().get('room_name'))
