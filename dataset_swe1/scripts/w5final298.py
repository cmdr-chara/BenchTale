import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    for _ in range(30):
        if drv.st().get('room_name')!='room_battle':return True
        drv.tap('z',0.2);time.sleep(0.3)
        drv.tap('x',0.1)
        drv.osk('right',0.05);drv.osk('right',0.05);drv.osk('right',0.05)
        drv.tap('z',0.15);time.sleep(0.2)
        drv.osk('down',0.06);drv.tap('z',0.15);time.sleep(0.5)
    return False
def scan():
    return shuttle.scan()
def carrying():
    pp,cl=scan()
    if pp[0] is None:return None
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)
def waterseeds():
    pp,cl=scan()
    if pp[0] is None:return []
    return [c for c in cl if c[0]<pp[0]-80]
def dense_pick():
    rows=list(range(150,245,8))
    for rnd in range(2):
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if carrying():return True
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
    return carrying()
def throw298():
    fleeif()
    # west to edge x<=282
    for _ in range(70):
        x,y=drv.pos()
        if x is None:break
        if x<=282:break
        drv.osk('left',0.12)
    # align y to exactly 298 — lattice step 3, fine taps
    for _ in range(90):
        x,y=drv.pos()
        if y is None:break
        if y==298:break
        if y<298:drv.osk('down',0.03)
        else:drv.osk('up',0.03)
        time.sleep(0.04)
    x,y=drv.pos()
    log('throw pos',x,y)
    if not carrying():
        log('no carry');return False
    drv.osk('left',0.1)  # ensure facing west press at edge
    time.sleep(0.08)
    drv.tap('z',0.3);time.sleep(1.6)
    ok=(carrying()==False)
    log('throw','ok' if ok else 'FAIL','at',x,y)
    return ok
thrown=0
for n in range(4):
    fleeif()
    if not dense_pick():
        log('PICK FAILED at seed',n,'thrown',thrown);break
    log('picked',n)
    if throw298():thrown+=1
    else:log('THROW FAIL seed',n)
    fleeif()
    ws=waterseeds()
    log('water count',len(ws),ws)
    if len(ws)>=2:
        ys=[c[1] for c in ws]
        if max(ys)-min(ys)>10:
            log('LANE MISMATCH — abort')
            break
log('shuttle end thrown',thrown)
# cross test rows: bridge surface read-row unknown; scan 260-300 step 3
for ty in range(262,302,3):
    fleeif()
    for _ in range(70):
        x,y=drv.pos()
        if x is None:break
        if x<=282:break
        drv.osk('left',0.12)
    for _ in range(90):
        x,y=drv.pos()
        if y is None:break
        if y==ty or abs(y-ty)<2:break
        if y<ty:drv.osk('down',0.03)
        else:drv.osk('up',0.03)
        time.sleep(0.03)
    a=drv.pos()
    drv.osk('left',1.3)
    b=drv.pos()
    log('cross row',ty,a,'->',b)
    if b[0] is not None and b[0]<270:
        log('ON BRIDGE — west end test')
        drv.osk('left',1.8)
        log('deep west',drv.pos())
        break
log('done',drv.pos(),drv.st().get('room_name'))
drv.shot()
