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

def scancl():
    pp,cl=shuttle.scan()
    return pp,sorted([(c[0],c[1]) for c in cl])

def carrying():
    pp,cl=shuttle.scan()
    if pp[0] is None:return None
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)

def verify_carry():
    drv.steer(400,290,maxit=18)
    return carrying()

def fast_pick():
    for rnd in range(2):
        rows=list(range(150,245,9))
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry():return True
            drv.steer(342,row,maxit=18)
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

def throw250():
    """carry to x281 row250, face west, throw. verify deploy."""
    fleeif()
    drv.steer(340,250,maxit=35)
    for _ in range(25):
        x,y=drv.pos()
        if x is None:break
        if x<=282 and y==250:break
        if y!=250:drv.osk('down' if y<250 else 'up',0.06)
        elif x>282:drv.osk('left',0.07)
    pos=drv.pos()
    drv.osk('left',0.3);drv.osk('left',0.05)
    if not carrying():
        print('no carry at throw!',flush=True);return False
    drv.tap('z',0.3)
    time.sleep(1.2)
    drv.osk('right',0.9)
    time.sleep(0.3)
    ok=carrying()==False
    print('throw deployed' if ok else 'throw FAILED',pos,flush=True)
    return ok

for rnd in range(4):
    fleeif()
    ok=fast_pick()
    print('rnd',rnd,'pick',ok,flush=True)
    if not ok:
        print('no more seeds pickable',flush=True)
        break
    throw250()
    # scan parking state
    drv.steer(360,250,maxit=15)
    pp,cl=scancl()
    west=[c for c in cl if c[0]<300]
    print('west seeds now',west,flush=True)

# crossing test rows 244-256
for row in (250,246,254,242,258):
    fleeif()
    drv.steer(340,row,maxit=25)
    for _ in range(20):
        x,y=drv.pos()
        if y is None or abs(y-row)<=1:break
        drv.osk('down' if y<row else 'up',0.06)
    a=drv.pos()
    drv.osk('left',2.0)
    b=drv.pos()
    print('cross row',row,a,'->',b,flush=True)
    if b[0] and b[0]<278:
        print('ON BRIDGE! pushing west',flush=True)
        drv.osk('left',2.5)
        print('deep west',drv.pos(),flush=True)
        break
print('done',drv.pos(),drv.st().get('room_name'))
