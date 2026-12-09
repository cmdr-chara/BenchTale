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
def verify_carry():
    # walk away east 40px; carry real only if cluster still adjacent after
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
def align298():
    for _ in range(140):
        x,y=drv.pos()
        if y is None:break
        if y==298:return True
        if 295<=y<=301:
            if y<298:drv.osk('down',0.03)
            else:drv.osk('up',0.03)
            time.sleep(0.04)
        else:
            if y<296:drv.osk('down',0.2)
            else:drv.osk('up',0.2)
            time.sleep(0.03)
    x,y=drv.pos()
    return y==298
def throw298():
    fleeif()
    for _ in range(80):
        fleeif()
        x,y=drv.pos()
        if x is None:break
        if x<=282:break
        drv.osk('left',0.12)
    if not align298():log('align imperfect',drv.pos())
    x,y=drv.pos()
    log('throw pos',x,y)
    drv.osk('left',0.1)
    time.sleep(0.08)
    drv.tap('z',0.3);time.sleep(1.6)
    ok=(carrying()==False)
    log('throw','ok' if ok else 'FAIL','at',x,y)
    return ok
thrown=0
for n in range(4):
    fleeif()
    if not dense_pick():
        log('PICK FAIL',n);break
    log('picked verified',n)
    if throw298():thrown+=1
    fleeif()
    ws=[c for c in bigclusters() if c[0]<300]
    log('water',ws)
    if len(ws)>=2:
        ys=[c[1] for c in ws]
        if max(ys)-min(ys)>12:
            log('LANE MISMATCH');break
log('thrown total',thrown)
if thrown>=4 or len([c for c in bigclusters() if c[0]<300])>=4:
    log('cross test')
    for ty in range(240,302,3):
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
            log('ON BRIDGE!!')
            drv.osk('left',1.8)
            log('deep west',drv.pos())
            break
log('DONE',drv.pos(),drv.st().get('room_name'))
drv.shot()
