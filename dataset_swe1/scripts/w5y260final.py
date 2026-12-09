import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle,nav
drv.attach()
def log(*a):print(*a,flush=True)
fleeif=nav.fleeif
LANE=277  # lattice row closest to grid lane y240
def scan():return shuttle.scan()
def carrying():
    pp,cl=scan()
    if pp[0] is None:return None
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)
def verify_carry():
    x0,y0=drv.pos()
    if x0 is None:return False
    fleeif()
    drv.osk('right',0.7);time.sleep(0.2)
    drv.osk('down',0.3);time.sleep(0.2)
    fleeif()
    pp,cl=scan()
    if pp[0] is None:return False
    near=any((c[0]-pp[0])**2+(c[1]-pp[1])**2<1100 for c in cl)
    log('verify_carry',near)
    return near
def bigclusters():
    pp,cl=scan()
    return [c for c in cl if c[2]>=100]
def dense_pick():
    rows=list(range(150,245,8))
    for rnd in range(3):
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry():return True
            nav.nav(342,row,tol=4,timeout=20)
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
def alignlane():
    for _ in range(140):
        x,y=drv.pos()
        if y is None:break
        if y==LANE:return True
        if LANE-8<=y<=LANE+8:
            if y<LANE:drv.osk('down',0.03)
            elif y>LANE:drv.osk('up',0.03)
            time.sleep(0.04)
        else:
            if y<LANE-4:drv.osk('down',0.12)
            else:drv.osk('up',0.12)
            time.sleep(0.03)
    x,y=drv.pos()
    return y==LANE
def throwlane():
    fleeif()
    oknav=0
    for attempt in range(3):
        nav.nav(282,LANE,tol=2,timeout=30)
        x,y=drv.pos()
        if x is not None and abs(x-282)<=3 and abs(y-LANE)<=2:oknav=1;break
        fleeif()
    if not oknav:log('NAV TO THROW SPOT FAILED',drv.pos())
    for _ in range(80):
        fleeif()
        x,y=drv.pos()
        if x is None:break
        if x<=282:break
        drv.osk('left',0.12)
    if not alignlane():log('align imperfect',drv.pos())
    x,y=drv.pos()
    log('throw pos',x,y)
    drv.osk('left',0.1)
    time.sleep(0.08)
    drv.tap('z',0.3);time.sleep(1.6)
    ok=(carrying()==False)
    log('throw','ok' if ok else 'FAIL','at',x,y)
    return ok
# PHASE 1: reentry reset
log('phase1 reset - exit west, reenter east')
nav.nav(290,343,tol=6,timeout=60)
# west along bypass out doorB
for i in range(150):
    fleeif()
    x,y=drv.pos()
    if x is None:continue
    if drv.st().get('room_name')!='room_water5':break
    before=(x,y)
    if y>352:drv.osk('up',0.15)
    elif y<346:drv.osk('down',0.15)
    else:drv.osk('left',0.3)
    if drv.pos()==before:drv.osk('down' if (i//2)%2 else 'up',0.1)
log('exited?',drv.pos(),drv.st().get('room_name'))
# reenter east
for i in range(120):
    fleeif()
    x,y=drv.pos()
    if x is None:continue
    if drv.st().get('room_name')=='room_water5':break
    before=(x,y)
    drv.osk('right',0.3)
    if drv.pos()==before:drv.osk('down' if (i//2)%2 else 'up',0.12)
log('reset done',drv.pos(),drv.st().get('room_name'))
# east along bypass then up corridor to platform
nav.nav(290,346,tol=5,timeout=60)
nav.nav(290,150,tol=6,timeout=60)
nav.nav(350,200,tol=10,timeout=30)
log('back on platform',drv.pos())
pp,cl=scan()
patchc=[c for c in cl if c[0]>300]
log('patch clusters after reset',patchc)
# PHASE 2: pick + throw 4 seeds at LANE
thrown=0
for n in range(4):
    fleeif()
    if not dense_pick():
        log('PICK FAIL',n);break
    log('picked verified',n)
    if throwlane():thrown+=1
    fleeif()
    ws=[c for c in bigclusters() if c[0]<300]
    log('water',ws)
log('thrown total',thrown)
# PHASE 3: cross test at lane rows
if thrown>=3:
    log('cross test')
    onbridge=False
    for ty in range(250,272,2):
        fleeif()
        for _ in range(70):
            x,y=drv.pos()
            if x is None:break
            if x<=282:break
            drv.osk('left',0.12)
        for _ in range(90):
            x,y=drv.pos()
            if y is None:break
            if abs(y-ty)<2:break
            if y<ty:drv.osk('down',0.03)
            else:drv.osk('up',0.03)
            time.sleep(0.03)
        a=drv.pos()
        drv.osk('left',1.3)
        b=drv.pos()
        log('cross row',ty,a,'->',b)
        if b[0] is not None and b[0]<270:
            log('ON BRIDGE at row',ty)
            onbridge=True
            break
    if onbridge:
        log('dismount seam probe')
        for sy in (250,254,258,262,266,270,246,274):
            fleeif()
            # reposition on bridge east end x205-215
            for _ in range(80):
                x,y=drv.pos()
                if x is None:break
                if 200<=x<=220:break
                if x>220:drv.osk('left',0.12)
                else:drv.osk('right',0.12)
            for _ in range(90):
                x,y=drv.pos()
                if y is None:break
                if abs(y-sy)<2:break
                if y<sy:drv.osk('down',0.03)
                else:drv.osk('up',0.03)
                time.sleep(0.03)
            a=drv.pos()
            drv.osk('left',1.6)
            b=drv.pos()
            log('seam row',sy,a,'->',b)
            if b[0] is not None and b[0]<180:
                log('*** DISMOUNTED WEST at row',sy,b)
                break
log('DONE',drv.pos(),drv.st().get('room_name'))
drv.shot('runs/devin_swe1/lane260end.png')
