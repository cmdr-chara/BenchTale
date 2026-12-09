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

def scancl():
    pp,cl=shuttle.scan()
    return sorted([(c[0],c[1]) for c in cl])

# reset via bell first
fleeif()
drv.steer(431,130,maxit=40)
drv.steer(434,90,maxit=30)
drv.osk('up',1.0)
drv.osk('up',0.1)
drv.tap('z',0.3)
time.sleep(1.0)
for _ in range(6):
    if not drv.st().get('msg'):break
    drv.tap('z',0.15);time.sleep(0.4)
time.sleep(1.0)
print('reset done',flush=True)

def verify_carry():
    drv.steer(400,290,maxit=16)
    return carrying()

def fast_pick():
    rows=list(range(150,245,9))
    for rnd in range(2):
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry():return True
            drv.steer(342,row,maxit=16)
            for _ in range(16):
                x,y=drv.pos()
                if x is None or x>425:break
                drv.osk('right',0.09);drv.tap('z',0.04)
            for _ in range(16):
                x,y=drv.pos()
                if x is None or x<342:break
                drv.osk('left',0.09);drv.tap('z',0.04)
    return verify_carry()

def throwrow(row):
    fleeif()
    drv.steer(340,row,maxit=30)
    for _ in range(20):
        x,y=drv.pos()
        if x is None:break
        if abs(y-row)<=0:break
        drv.osk('down' if y<row else 'up',0.06)
    drv.osk('left',1.2)
    pos=drv.pos()
    drv.osk('left',0.3);drv.osk('left',0.05)
    if not carrying():
        print('no carry',flush=True);return False
    drv.tap('z',0.3)
    time.sleep(1.2)
    drv.osk('right',0.9)
    time.sleep(0.3)
    ok=carrying()==False
    print('throw@',row,'deployed' if ok else 'FAILED',pos,flush=True)
    return ok

for rnd in range(4):
    fleeif()
    ok=fast_pick()
    print('rnd',rnd,'pick',ok,flush=True)
    if not ok:break
    throwrow(150)

for row in (150,146,154,142,158,134,166):
    fleeif()
    drv.steer(340,row,maxit=25)
    for _ in range(18):
        x,y=drv.pos()
        if y is None or abs(y-row)<=1:break
        drv.osk('down' if y<row else 'up',0.06)
    a=drv.pos()
    drv.osk('left',2.2)
    b=drv.pos()
    print('cross row',row,a,'->',b,flush=True)
    if b[0] and b[0]<270:
        print('WEST PROGRESS',b,flush=True)
        drv.osk('left',2.5)
        print('deeper',drv.pos(),flush=True)
        break
print('done',drv.pos())
