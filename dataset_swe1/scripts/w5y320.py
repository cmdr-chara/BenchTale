import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle
drv.attach()
LOG=open('runs/devin_swe1/y320log.txt','a',buffering=1)
def log(*a):
    m=' '.join(str(x) for x in a)
    print(m,flush=True);LOG.write(m+'\n')

def fleeif():
    if drv.st().get('room_name')=='room_battle':
        for _ in range(16):
            if drv.st().get('room_name')!='room_battle':break
            drv.tap('z',0.2);time.sleep(0.25)
            drv.tap('x',0.1)
            drv.osk('right',0.05);drv.osk('right',0.05);drv.osk('right',0.05)
            drv.tap('z',0.15);time.sleep(0.2)
            drv.osk('down',0.06);drv.tap('z',0.15);time.sleep(0.35)

def carrying():
    pp,cl=shuttle.scan()
    if pp[0] is None:return None
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)

# PHASE 1: west pocket -> platform
log('phase1 start',drv.pos())
fleeif()
# south to y346-352 then east
drv.steer(161,348,maxit=30)
log('south',drv.pos())
for i in range(100):
    fleeif()
    x,y=drv.pos()
    if x is None:time.sleep(0.3);continue
    if x>285 and y<345:break
    if x>=288 and x<=292 and y>345:
        drv.osk('up',0.25);continue
    if x<288:
        drv.osk('right',0.2)
        if y<346:drv.osk('down',0.1)
        if y>352:drv.osk('up',0.1)
    else:
        drv.osk('up',0.2)
    if i%25==0:log('nav',x,y)
log('corridor phase done',drv.pos())
# up corridor to platform
fleeif()
drv.steer(290,250,maxit=60)
log('platform entry',drv.pos())

# PHASE 2: bell reset attempt
fleeif()
drv.steer(434,160,maxit=30)
drv.steer(434,100,maxit=20)
drv.osk('up',1.0)
log('north reach',drv.pos())
drv.osk('up',0.1)
drv.tap('z',0.3);time.sleep(1.2)
for _ in range(6):
    if not drv.st().get('msg'):break
    drv.tap('z',0.15);time.sleep(0.5)
log('bell attempted')

# PHASE 3: pick+throw 4x at y320
def verify_carry():
    drv.steer(400,290,maxit=14)
    return carrying()

def fast_pick():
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

ROW=320
def throw_row():
    fleeif()
    drv.steer(340,ROW,maxit=35)
    for _ in range(30):
        x,y=drv.pos()
        if x is None:break
        if x<=281 and y==ROW:break
        if y!=ROW:drv.osk('down' if y<ROW else 'up',0.05)
        elif x>281:drv.osk('left',0.06)
    pos=drv.pos()
    drv.osk('left',0.3);drv.osk('left',0.05)
    if not carrying():
        log('no carry at throw');return False
    drv.tap('z',0.3);time.sleep(1.3)
    drv.osk('right',0.9);time.sleep(0.3)
    ok=carrying()==False
    log('throw@'+str(ROW),'ok' if ok else 'FAIL',pos)
    return ok

for rnd in range(4):
    fleeif()
    if not fast_pick():
        log('rnd',rnd,'no pick')
        continue
    throw_row()

# PHASE 4: cross west at y320
fleeif()
drv.steer(340,ROW,maxit=30)
for _ in range(25):
    x,y=drv.pos()
    if y is None or y==ROW:break
    drv.osk('down' if y<ROW else 'up',0.05)
a=drv.pos()
drv.osk('left',2.2)
b=drv.pos()
log('cross@320',a,'->',b)
if b[0] and b[0]<270:
    drv.osk('left',2.0)
    log('west end',drv.pos())
    # probe stepping off west
    for dy in (0,-20,20,-40,40,-60,60):
        target=ROW+dy
        for _ in range(15):
            x,y=drv.pos()
            if y is None or y==target:break
            drv.osk('down' if y<target else 'up',0.05)
        a=drv.pos()
        drv.osk('left',1.2)
        b=drv.pos()
        log('off-west y',target,a,'->',b)
        if b[0] and b[0]<190:
            log('WEST BANK REACHED')
            break
log('done',drv.pos(),drv.st().get('room_name'))
