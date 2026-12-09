import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a):print(*a,flush=True)

def boards():
    b=drv.st().get('boards')
    if not b:return []
    return [(int(float(p.split('|')[0])),int(float(p.split('|')[1]))) for p in b.split(';') if p]

def fleeif():
    for _ in range(25):
        if drv.st().get('room_name')!='room_battle':return True
        drv.tap('z',0.2);time.sleep(0.3)
        drv.tap('x',0.1)
        drv.osk('right',0.15)
        drv.tap('z',0.15);time.sleep(0.2)
        drv.osk('down',0.06);drv.tap('z',0.15);time.sleep(0.4)
    return False

def dead():
    return drv.st().get('room_name')=='room_gameover'

def nav(tx,ty,maxit=80):
    for i in range(maxit):
        fleeif()
        if dead():return False
        p=drv.pos()
        if p[0] is None:time.sleep(0.2);continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=2 and abs(dy)<=2:return True
        if abs(dx)>2 and abs(dy)>2:
            drv.osk('right' if dx>0 else 'left',0.07);drv.osk('down' if dy>0 else 'up',0.07)
        elif abs(dx)>2:drv.osk('right' if dx>0 else 'left',0.09)
        else:drv.osk('down' if dy>0 else 'up',0.09)
    return False

def carried():
    pp=drv.pos()
    if pp[0] is None:return False
    return any(abs(b[0]-pp[0])<=10 and abs(b[1]-pp[1])<=14 for b in boards())

def pick(sx,sy):
    for attempt in range(4):
        if carried():return True
        nav(sx,sy+12,maxit=50)
        drv.osk('up',0.06);time.sleep(0.12)
        drv.tap('z',0.25);time.sleep(0.7)
        if carried():
            log('picked',sx,sy)
            return True
    log('pick FAIL',sx,sy)
    return False

# PHASE 0: gameover reload
for i in range(40):
    if not dead():break
    drv.tap('z',0.25);time.sleep(0.8)
log('post-reload room',drv.st().get('room_name'),drv.pos())

# PHASE 1: water4 east
for i in range(400):
    fleeif()
    if dead():log('DIED p1');sys.exit(1)
    rm=drv.st().get('room_name')
    if rm=='room_water_bridgepuzz1':break
    if rm!='room_water4':time.sleep(0.3);continue
    before=drv.pos()
    if before[0] is None:time.sleep(0.3);continue
    drv.osk('right',0.5)
    after=drv.pos()
    if before==after:
        drv.osk('down' if i%2 else 'up',0.25)
log('in bridgepuzz1',drv.pos(),boards())

# PHASE 2: bridgepuzz1 — count parked water boards (y140 row); patch seeds are the others
def bp_parked():
    return sorted([b for b in boards() if b[1]==140])
def bp_patch():
    return [b for b in boards() if b[1]!=140]

for rnd in range(6):
    fleeif()
    if dead():log('DIED p2');sys.exit(1)
    if len(bp_parked())>=4:break
    if carried():
        pass
    else:
        cands=bp_patch()
        if not cands:log('bp no patch boards');break
        # pick the southernmost-first (most reliably reachable)
        cands.sort(key=lambda b:-b[1])
        if not pick(*cands[0]):
            for c in cands[1:]:
                if pick(*c):break
    if carried():
        nav(258,123,maxit=60)
        for _ in range(15):
            x,y=drv.pos()
            if x is None:break
            if x>=256 and abs(y-123)<=1:break
            if abs(y-123)>1:drv.osk('down' if y<123 else 'up',0.06)
            elif x<256:drv.osk('right',0.07)
        drv.osk('right',0.1);time.sleep(0.1)
        drv.tap('z',0.25);time.sleep(1.6)
        log('bp throw, parked',bp_parked())
log('bp final parked',bp_parked())

# cross at row 128 (verified)
fleeif()
nav(230,128,maxit=60)
drv.osk('right',1.2)
b=drv.pos()
log('bp cross128',b)
if b[0] and b[0]>260:
    drv.osk('right',2.5)
    for _ in range(30):
        if drv.st().get('room_name')=='room_water5':break
        drv.osk('right',0.5);time.sleep(0.3)
log('room',drv.st().get('room_name'),drv.pos(),boards())
if drv.st().get('room_name')!='room_water5':
    log('FAILED to enter water5');sys.exit(1)

# PHASE 3: corridor east + up to platform
nav(150,360)
nav(420,362,maxit=110)
log('east end',drv.pos())
nav(425,250,maxit=110)
log('platform',drv.pos(),'boards',boards())
log('MASTER PHASES DONE')
