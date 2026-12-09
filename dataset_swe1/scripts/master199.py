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

# PHASE 0: gameover reload
for i in range(30):
    s=drv.st()
    if s.get('room_name')!='room_gameover':break
    drv.tap('z',0.25);time.sleep(0.7)
log('after reload',drv.st().get('room_name'),drv.pos())

# PHASE 1: trek east through water4 to bridgepuzz1
for i in range(300):
    fleeif()
    rm=drv.st().get('room_name')
    if rm=='room_water_bridgepuzz1':break
    if rm!='room_water4':time.sleep(0.3);continue
    before=drv.pos()
    if before[0] is None:time.sleep(0.3);continue
    drv.osk('right',0.5)
    after=drv.pos()
    if before==after:
        drv.osk('down' if i%2 else 'up',0.25)
log('in bridgepuzz1',drv.pos())

# PHASE 2: rebuild bridgepuzz1 bridge
def verify_carry_bp():
    drv.steer(232,142,maxit=20)
    return carrying()

def dense_pick_bp():
    rows=list(range(58,120,7))
    for rnd in range(4):
        if verify_carry_bp():return True
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry_bp():return True
            drv.steer(175,row,maxit=20)
            for _ in range(20):
                x,y=drv.pos()
                if x is None or x>250:break
                drv.osk('right',0.1);drv.tap('z',0.05)
            for _ in range(20):
                x,y=drv.pos()
                if x is None or x<175:break
                drv.osk('left',0.1);drv.tap('z',0.05)
    return verify_carry_bp()

def throweast_bp():
    fleeif()
    drv.steer(258,123,maxit=50)
    for _ in range(20):
        x,y=drv.pos()
        if x is None:break
        if x>=256 and abs(y-123)<=1:break
        if abs(y-123)>1:drv.osk('down' if y<123 else 'up',0.06)
        elif x<256:drv.osk('right',0.07)
    drv.osk('right',0.35);drv.osk('right',0.05)
    if not carrying():
        log('bp no carry at throw');return
    drv.tap('z',0.3);time.sleep(1.2)
    log('bp thrown')

for rnd in range(4):
    fleeif()
    if not dense_pick_bp():
        log('bp rnd',rnd,'no pick')
        continue
    throweast_bp()
# cross east
for row in (123,130,144):
    fleeif()
    drv.steer(200,row,maxit=35)
    for _ in range(18):
        x,y=drv.pos()
        if y is None or abs(y-row)<=1:break
        drv.osk('down' if y<row else 'up',0.06)
    drv.osk('right',2.5)
    b=drv.pos()
    log('bp cross',row,b)
    if b[0] and b[0]>280:
        drv.osk('right',2.5)
        break
for _ in range(20):
    if drv.st().get('room_name')=='room_water5':break
    drv.osk('right',0.5);time.sleep(0.3)
log('in water5',drv.pos())

# PHASE 3: up corridor to platform
fleeif()
for i in range(120):
    fleeif()
    x,y=drv.pos()
    if x is None:time.sleep(0.3);continue
    if x>=288 and x<=292 and y<=250:break
    if abs(x-290)>3:
        drv.osk('right' if x<290 else 'left',0.15)
    else:
        drv.osk('up',0.2)
    if i%30==0:log('corridor',x,y)
log('platform',drv.pos())

# PHASE 4: bell reset
fleeif()
drv.steer(434,160,maxit=30)
drv.steer(434,100,maxit=20)
drv.osk('up',1.0)
drv.osk('up',0.1)
drv.tap('z',0.3);time.sleep(1.2)
for _ in range(6):
    if not drv.st().get('msg'):break
    drv.tap('z',0.15);time.sleep(0.5)
log('bell rung?')

# PHASE 5: 4x pick + throw at y320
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

def throw_row():
    fleeif()
    for _ in range(30):
        x,y=drv.pos()
        if x is None:break
        if x<=281 and y in (197,198,199,200,201):break
        if y<198:drv.osk('down',0.06)
        elif y>201:drv.osk('up',0.06)
        elif x>281:drv.osk('left',0.06)
        else:break
    pos=drv.pos()
    drv.osk('left',0.3);drv.osk('left',0.05)
    if not carrying():
        log('no carry throw');return False
    drv.tap('z',0.3);time.sleep(1.4)
    drv.osk('right',1.0);time.sleep(0.3)
    ok=carrying()==False
    log('throw','ok' if ok else 'FAIL',pos)
    return ok

for rnd in range(4):
    fleeif()
    if not dense_pick():
        log('w5 rnd',rnd,'no pick')
        continue
    throw_row()

# PHASE 6: cross
fleeif()
for _ in range(25):
    x,y=drv.pos()
    if y is None or y in (197,198,199,200,201):break
    drv.osk('down' if y<199 else 'up',0.05)
a=drv.pos()
drv.osk('left',2.5)
b=drv.pos()
log('cross@320',a,'->',b)
if b[0] and b[0]<270:
    drv.osk('left',2.5)
    log('deep west',drv.pos())
    drv.shot()
log('done',drv.pos(),drv.st().get('room_name'))
