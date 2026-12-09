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

def boards():
    b=drv.st().get('boards')
    if not b:return []
    out=[]
    for part in b.split(';'):
        if not part:continue
        x,y=part.split('|')
        out.append((int(float(x)),int(float(y))))
    return out

def carrying():
    p=drv.pos()
    if p[0] is None:return False
    for bx,by in boards():
        if abs(bx-p[0])<=8 and abs(by-p[1])<=10:return True
    return False

def scan_carrying():
    pp,cl=shuttle.scan()
    if pp[0] is None:return None
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)

# PHASE 1: trek east through water4
for i in range(400):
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
log('in bridgepuzz1',drv.pos(),'boards',boards())

# PHASE 2: rebuild bridgepuzz1 bridge using boards positions
def dense_pick_bp():
    for rnd in range(6):
        if carrying():return True
        bs=boards()
        p=drv.pos()
        if p[0] is None:continue
        # target nearest board that is in the patch area (x<250)
        cands=[b for b in bs if b[0]<250]
        if not cands:
            log('bp no patch boards visible');return False
        t=min(cands,key=lambda b:(b[0]-p[0])**2+(b[1]-p[1])**2)
        # walk onto it
        for it in range(30):
            fleeif()
            p=drv.pos()
            if p[0] is None:break
            dx=t[0]-p[0];dy=t[1]-p[1]
            if abs(dx)<=3 and abs(dy)<=4:
                f='right' if abs(dx)>abs(dy) and dx>0 else 'left' if abs(dx)>abs(dy) else 'down' if dy>0 else 'up'
                drv.osk(f,0.05)
                drv.tap('z',0.2);time.sleep(0.6)
                if carrying():log('bp picked',t);return True
                # nudge around
                drv.osk('down',0.05);drv.tap('z',0.15);time.sleep(0.3)
                if carrying():log('bp picked',t);return True
                drv.osk('up',0.1);drv.tap('z',0.15);time.sleep(0.3)
                if carrying():log('bp picked',t);return True
                break
            if abs(dx)>3:drv.osk('right' if dx>0 else 'left',0.1)
            elif abs(dy)>4:drv.osk('down' if dy>0 else 'up',0.1)
    return carrying()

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
        log('bp no carry at throw');return False
    drv.tap('z',0.3);time.sleep(1.2)
    ok=not carrying()
    log('bp throw','ok' if ok else 'FAIL','boards',boards())
    return ok

for rnd in range(5):
    fleeif()
    nb=len(boards())
    if nb==0:log('bp boards vanished?')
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
log('in water5',drv.pos(),'boards',boards())

# PHASE 3: up corridor to platform
fleeif()
for i in range(150):
    fleeif()
    x,y=drv.pos()
    if x is None:time.sleep(0.3);continue
    if x>=288 and x<=292 and y<=250:break
    if abs(x-290)>3:
        drv.osk('right' if x<290 else 'left',0.15)
    else:
        drv.osk('up',0.2)
log('platform',drv.pos(),'boards',boards())
log('TREK DONE')
