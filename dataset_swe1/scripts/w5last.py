import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    for _ in range(20):
        if drv.st().get('room_name')!='room_battle':return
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
    drv.steer(400,300,maxit=14)
    return carrying()
def dense_pick():
    rows=list(range(150,245,8))
    for rnd in range(2):
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry():return True
            drv.steer(342,row,maxit=14)
            for _ in range(16):
                x,y=drv.pos()
                if x is None or x>425:break
                drv.osk('right',0.08);drv.tap('z',0.04)
            for _ in range(16):
                x,y=drv.pos()
                if x is None or x<342:break
                drv.osk('left',0.08);drv.tap('z',0.04)
    return verify_carry()
def throw322():
    fleeif()
    for _ in range(35):
        x,y=drv.pos()
        if y is None:
            fleeif()
            x,y=drv.pos()
            if y is None:return False
        if y==322:break
        drv.osk('down' if y<322 else 'up',0.05)
    for _ in range(35):
        x,y=drv.pos()
        if x is None:
            fleeif()
            x,y=drv.pos()
            if x is None:return False
        if x<=281:break
        drv.osk('left',0.08)
        x,y=drv.pos()
        if y is not None and y!=322:drv.osk('down' if y<322 else 'up',0.04)
    pos=drv.pos()
    drv.osk('left',0.3);drv.osk('left',0.05)
    if not carrying():
        log('no carry');return False
    drv.tap('z',0.3);time.sleep(1.4)
    drv.osk('right',1.0);time.sleep(0.3)
    ok=carrying()==False
    log('throw322','ok' if ok else 'FAIL',pos)
    return ok

fleeif()
log('start',drv.pos())
if dense_pick():
    log('picked')
    throw322()
else:
    log('no pick — maybe already carrying or patch empty')

# crossing test
fleeif()
for _ in range(25):
    x,y=drv.pos()
    if y is None:break
    if y==322:break
    drv.osk('down' if y<322 else 'up',0.05)
for _ in range(25):
    x,y=drv.pos()
    if x is None:break
    if x<=281:break
    drv.osk('left',0.08)
    if y!=322 and y is not None:drv.osk('down' if y<322 else 'up',0.04)
a=drv.pos()
drv.osk('left',2.5)
b=drv.pos()
log('cross',a,'->',b)
if b[0] and b[0]<270:
    drv.osk('left',2.5)
    log('deep west',drv.pos())
    drv.shot()
log('done',drv.pos(),drv.st().get('room_name'))
