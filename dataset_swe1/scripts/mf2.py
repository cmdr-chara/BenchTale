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
    if drv.ib():
        drv.flee()

def dead():return drv.st().get('room_name')=='room_gameover'

def nav(tx,ty,maxit=90,tol=2):
    for i in range(maxit):
        fleeif()
        if dead():return False
        p=drv.pos()
        if p[0] is None:time.sleep(0.2);continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        if abs(dx)>tol and abs(dy)>tol:
            drv.osk('right' if dx>0 else 'left',0.07);drv.osk('down' if dy>0 else 'up',0.07)
        elif abs(dx)>tol:drv.osk('right' if dx>0 else 'left',0.09)
        else:drv.osk('down' if dy>0 else 'up',0.09)
    return False

def carried():
    pp=drv.pos()
    if pp[0] is None:return False
    return any(abs(b[0]-pp[0])<=10 and abs(b[1]-pp[1])<=14 for b in boards())

def pickmulti(sx,sy):
    if carried():return True
    for ax,ay,face in ((sx,sy+12,'up'),(sx,sy+13,'up'),(sx+12,sy,'left'),(sx-12,sy,'right'),(sx,sy-12,'down'),(sx-1,sy+11,'up')):
        nav(ax,ay,maxit=50)
        for _ in range(6):
            p=drv.pos()
            if p[0] is None:break
            dx=ax-p[0];dy=ay-p[1]
            if abs(dx)<=1 and abs(dy)<=1:break
            if abs(dx)>1:drv.osk('right' if dx>0 else 'left',0.05)
            elif abs(dy)>1:drv.osk('down' if dy>0 else 'up',0.05)
        drv.osk(face,0.06);time.sleep(0.15)
        drv.tap('z',0.3);time.sleep(0.8)
        if carried():
            log('picked',sx,sy,'via',ax,ay,face)
            return True
    log('pick FAIL',sx,sy)
    return False

# PHASE 0: gameover reload
for i in range(40):
    if not dead():break
    drv.tap('z',0.25);time.sleep(0.8)
log('post-reload',drv.st().get('room_name'),drv.pos())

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

# PHASE 2: bridgepuzz1 rebuild
def bp_parked():return sorted([b for b in boards() if b[1]==140])
def bp_patch():return [b for b in boards() if b[1]!=140 and not (abs(b[0]-(drv.pos()[0] or -999))<=10 and abs(b[1]-(drv.pos()[1] or -999))<=14)]

for rnd in range(7):
    fleeif()
    if dead():log('DIED p2');sys.exit(1)
    if len(bp_parked())>=4:break
    if not carried():
        cands=bp_patch()
        if not cands:log('bp no patch');break
        cands.sort(key=lambda b:-b[1])
        got=False
        for c in cands:
            if pickmulti(*c):got=True;break
        if not got:continue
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
if len(bp_parked())<4:log('BP INCOMPLETE');sys.exit(1)

# cross row 128
fleeif()
nav(230,128,maxit=60)
drv.osk('right',1.2)
b=drv.pos()
log('cross128',b)
if not (b[0] and b[0]>260):
    log('CROSS FAIL');sys.exit(1)
drv.osk('right',2.5)
for _ in range(30):
    if drv.st().get('room_name')=='room_water5':break
    drv.osk('right',0.5);time.sleep(0.3)
if drv.st().get('room_name')!='room_water5':
    log('no water5');sys.exit(1)
log('in water5',drv.pos(),boards())

# PHASE 3: corridor + platform
nav(150,360)
nav(420,362,maxit=120)
log('eastend',drv.pos())
nav(425,252,maxit=120)
log('platform',drv.pos(),boards())
if dead():log('DIED p3');sys.exit(1)
log('MF2 DONE — ready for science')
