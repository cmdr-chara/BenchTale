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

# reenter water5 east from bridgepuzz1 (bridge still built: align row then east)
log('start',drv.pos(),drv.st().get('room_name'))
if drv.st().get('room_name')=='room_water_bridgepuzz1':
    fleeif()
    for row in (123,144):
        for _ in range(20):
            x,y=drv.pos()
            if y is None or abs(y-row)<=1:break
            drv.osk('down' if y<row else 'up',0.06)
        drv.osk('right',2.5)
        b=drv.pos()
        if b[0] and b[0]>280:break
    drv.osk('right',2.5)
    for _ in range(20):
        if drv.st().get('room_name')=='room_water5':break
        drv.osk('right',0.5);time.sleep(0.3)
log('in water5',drv.pos())

# bottom bypass: pin y348, east with jiggle to x290, then north corridor
fleeif()
drv.steer(150,348,maxit=40)
for i in range(140):
    fleeif()
    x,y=drv.pos()
    if x is None:time.sleep(0.3);continue
    if x>=287 and x<=293 and y<300:break
    if x<287:
        drv.osk('right',0.2)
        if y<346:drv.osk('down',0.08)
        if y>352:drv.osk('up',0.08)
    else:
        drv.osk('up',0.25)
    if i%30==0:log('bypass',x,y)
# continue up corridor to platform rows <250
for i in range(80):
    fleeif()
    x,y=drv.pos()
    if x is None:time.sleep(0.3);continue
    if y<245:break
    before=(x,y)
    drv.osk('up',0.3)
    if before==drv.pos():
        drv.osk('left' if (i//2)%2 else 'right',0.12)
log('platform reached?',drv.pos())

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
                fleeif()
                drv.osk('right',0.08);drv.tap('z',0.04)
            for _ in range(16):
                x,y=drv.pos()
                if x is None or x<342:break
                fleeif()
                drv.osk('left',0.08);drv.tap('z',0.04)
    return verify_carry()

ROW=240
def throw_row():
    fleeif()
    for _ in range(40):
        x,y=drv.pos()
        if y is None:
            fleeif()
            x,y=drv.pos()
            if y is None:return False
        if y==ROW:break
        drv.osk('down' if y<ROW else 'up',0.05)
    for _ in range(40):
        x,y=drv.pos()
        if x is None:
            fleeif()
            x,y=drv.pos()
            if x is None:return False
        if x<=281:break
        drv.osk('left',0.08)
        x,y=drv.pos()
        if y is not None and y!=ROW:drv.osk('down' if y<ROW else 'up',0.04)
    pos=drv.pos()
    drv.osk('left',0.3);drv.osk('left',0.05)
    if not carrying():
        log('no carry');return False
    drv.tap('z',0.3);time.sleep(1.4)
    drv.osk('right',1.0);time.sleep(0.3)
    ok=carrying()==False
    log('throw','ok' if ok else 'FAIL',pos)
    return ok

for rnd in range(4):
    fleeif()
    if not dense_pick():
        log('rnd',rnd,'no pick');continue
    throw_row()

# cross at ROW then probe north along west bank
fleeif()
for _ in range(30):
    x,y=drv.pos()
    if y is None:break
    if y==ROW:break
    drv.osk('down' if y<ROW else 'up',0.05)
for _ in range(30):
    x,y=drv.pos()
    if x is None:break
    if x<=281:break
    drv.osk('left',0.08)
    if y is not None and y!=ROW:drv.osk('down' if y<ROW else 'up',0.04)
a=drv.pos()
drv.osk('left',2.5)
b=drv.pos()
log('cross',a,'->',b)
if b[0] and b[0]<270:
    drv.osk('left',2.0)
    log('west end',drv.pos())
    for i in range(100):
        fleeif()
        x,y=drv.pos()
        if x is None:time.sleep(0.3);continue
        if y<100 and 80<=x<=160:
            log('NEAR DOORC',x,y);break
        before=(x,y)
        drv.osk('up',0.35)
        if before==drv.pos():
            drv.osk('left' if (i//2)%2 else 'right',0.15)
        if i%25==0:log('north',x,y)
log('done',drv.pos(),drv.st().get('room_name'))
drv.shot()
