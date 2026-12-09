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

# ring bell to reset (seeds currently split across lanes/patch)
fleeif()
drv.steer(431,130,maxit=40)
drv.steer(434,90,maxit=30)
drv.osk('up',1.0);drv.osk('up',0.1)
drv.tap('z',0.3);time.sleep(1.0)
for _ in range(6):
    if not drv.st().get('msg'):break
    drv.tap('z',0.15);time.sleep(0.4)
print('reset',flush=True)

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

def throw250():
    fleeif()
    drv.steer(340,250,maxit=30)
    for _ in range(22):
        x,y=drv.pos()
        if x is None:break
        if x<=282 and y==250:break
        if y!=250:drv.osk('down' if y<250 else 'up',0.06)
        elif x>282:drv.osk('left',0.07)
    drv.osk('left',0.3);drv.osk('left',0.05)
    if not carrying():print('nocarry',flush=True);return False
    drv.tap('z',0.3);time.sleep(1.2)
    drv.osk('right',0.9);time.sleep(0.3)
    ok=carrying()==False
    print('throw250','ok' if ok else 'FAIL',flush=True)
    return ok

for rnd in range(4):
    fleeif()
    if not fast_pick():print('no pick rnd',rnd,flush=True);continue
    throw250()

# board the bridge and scan the west end finely incl y262-268
drv.steer(340,250,maxit=30)
for _ in range(20):
    x,y=drv.pos()
    if y is None or y==250:break
    drv.osk('down' if y<250 else 'up',0.06)
drv.osk('left',2.0)
print('west end',drv.pos(),flush=True)
endpos=drv.pos()
if endpos[0] and endpos[0]<281:
    # probe every reachable y at the west end with west pushes
    for y in range(238,272):
        drv.steer(endpos[0],250,maxit=15)
        for _ in range(15):
            x,yy=drv.pos()
            if yy is None or yy==y:break
            drv.osk('down' if yy<y else 'up',0.05)
        a=drv.pos()
        drv.osk('left',0.8)
        b=drv.pos()
        if a!=b:print('y',y,a,'->',b,flush=True)
        if b[0] and b[0]<endpos[0]-2:
            print('WESTWARD MOVE at y',y,flush=True)
            break
print('done',drv.pos())
