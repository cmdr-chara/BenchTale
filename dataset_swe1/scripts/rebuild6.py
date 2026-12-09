import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    for _ in range(30):
        if drv.st().get('room_name')!='room_battle':return True
        drv.tap('z',0.15);time.sleep(0.25)
        drv.tap('x',0.08);time.sleep(0.1)
        drv.osk('right',0.05);drv.osk('right',0.05);drv.osk('right',0.05)
        drv.tap('z',0.12);time.sleep(0.2)
        drv.osk('down',0.06);drv.tap('z',0.12);time.sleep(0.5)
    return False
def carrying():
    pp,cl=shuttle.scan()
    if pp[0] is None:return False
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)
def verify_carry():
    drv.steer(232,142,maxit=25)
    return carrying()
def pick_one():
    for rnd in range(4):
        fleeif()
        if verify_carry():return True
        rows=list(range(58,120,7))
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry():return True
            drv.steer(175,row,maxit=25)
            for _ in range(20):
                x,y=drv.pos()
                if x is None or x>250:break
                fleeif()
                drv.osk('right',0.1)
                drv.tap('z',0.05)
            for _ in range(20):
                x,y=drv.pos()
                if x is None or x<175:break
                fleeif()
                drv.osk('left',0.1)
                drv.tap('z',0.05)
    return verify_carry()
def throw_east():
    fleeif()
    drv.steer(258,123,maxit=60)
    for _ in range(20):
        x,y=drv.pos()
        if x is None:break
        if x>=256 and abs(y-123)<=1:break
        if abs(y-123)>1:drv.osk('down' if y<123 else 'up',0.06)
        elif x<256:drv.osk('right',0.07)
    drv.osk('right',0.35);drv.osk('right',0.05)
    drv.tap('z',0.3)
    time.sleep(1.2)
    ok=not carrying()
    log('throw','ok' if ok else 'FAIL')
    return ok
for n in range(3):
    fleeif()
    if not pick_one():
        log('pick fail',n);break
    log('picked',n)
    throw_east()
log('cross test')
for row in (123,130,137,144,116):
    fleeif()
    drv.steer(200,row,maxit=40)
    for _ in range(20):
        x,y=drv.pos()
        if y is None or abs(y-row)<=1:break
        drv.osk('down' if y<row else 'up',0.06)
    drv.osk('right',2.5)
    b=drv.pos()
    log('cross row',row,'->',b)
    if b[0] and b[0]>280:
        log('CROSSED')
        drv.osk('right',2.5)
        log('deep',drv.pos(),drv.st().get('room_name'))
        break
log('done',drv.pos(),drv.st().get('room_name'))
