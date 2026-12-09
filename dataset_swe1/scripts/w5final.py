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

def verify_carry_neutral():
    drv.steer(400,300,maxit=30)
    return carrying()

def dense_pick():
    # sweep whole upper platform x335-470 rows 140-300 (includes stray seed area)
    rows=list(range(140,305,9))
    for rnd in range(5):
        if verify_carry_neutral():return True
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry_neutral():return True
            drv.steer(335,row,maxit=25)
            for _ in range(22):
                x,y=drv.pos()
                if x is None or x>470:break
                drv.osk('right',0.1)
                drv.tap('z',0.05)
            for _ in range(22):
                x,y=drv.pos()
                if x is None or x<335:break
                drv.osk('left',0.1)
                drv.tap('z',0.05)
    return verify_carry_neutral()

def throw150():
    fleeif()
    drv.steer(340,150,maxit=35)
    for _ in range(20):
        x,y=drv.pos()
        if x is None:break
        if abs(y-150)<=1:break
        drv.osk('down' if y<150 else 'up',0.06)
    drv.osk('left',1.5)  # to edge
    pos=drv.pos()
    drv.osk('left',0.25);drv.osk('left',0.05)
    c0=carrying()
    if not c0:
        print('not carrying at throw spot!',flush=True)
        return False
    drv.tap('z',0.3)
    time.sleep(1.0)
    drv.osk('right',0.8)
    time.sleep(0.3)
    c1=carrying()
    print('throw150 deployed' if c1==False else 'throw150 FAILED',pos,flush=True)
    return c1==False

deployed=0
for rnd in range(5):
    fleeif()
    ok=dense_pick()
    print('rnd',rnd,'pick',ok,flush=True)
    if not ok:break
    if throw150():deployed+=1
print('total deployed this run',deployed,flush=True)

# test crossing at rows around 150
for row in (150,146,154,142,158):
    fleeif()
    drv.steer(340,row,maxit=30)
    for _ in range(20):
        x,y=drv.pos()
        if y is None or abs(y-row)<=1:break
        drv.osk('down' if y<row else 'up',0.06)
    a=drv.pos()
    drv.osk('left',2.2)
    b=drv.pos()
    print('cross row',row,a,'->',b,flush=True)
    if b[0] and b[0]<278:
        print('CROSSING! pushing west')
        drv.osk('left',2.0)
        print('deep west',drv.pos())
        break
print('done',drv.pos(),drv.st().get('room_name'))
