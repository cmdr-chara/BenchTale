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
    # clusters west of player-ish: those in channel area (screen x<400 when player near x281 edge)
    pp,cl=scan()
    if pp[0] is None:return []
    return [c for c in cl if c[0]<pp[0]-80]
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
def verify_carry():
    fleeif()
    return carrying()
def throw_exact_lane(targety=300):
    # navigate west to x<=281 edge first
    fleeif()
    for _ in range(60):
        x,y=drv.pos()
        if x is None:break
        if x<=282:break
        drv.osk('left',0.12)
    # align y EXACTLY with fine taps, no lateral movement after
    for _ in range(80):
        x,y=drv.pos()
        if y is None:break
        if y==targety:break
        drv.osk('down' if y<targety else 'up',0.04)
    # final verify position before throw
    x,y=drv.pos()
    log('throw pos',x,y)
    if y!=targety:
        log('LANE ALIGN FAIL y',y)
    drv.osk('left',0.15)  # face/press west into edge
    time.sleep(0.1)
    if not carrying():
        log('no carry at throw');return None
    drv.tap('z',0.3);time.sleep(1.6)
    ok=(carrying()==False)
    log('throw','ok' if ok else 'FAIL')
    return ok
# MAIN: 4 seeds with lane verification
firstlane=None
for n in range(4):
    fleeif()
    if not dense_pick():
        log('PICK FAILED seed',n);break
    log('picked seed',n)
    before=waterseeds()
    if not throw_exact_lane(300):
        log('THROW FAILED seed',n);break
    time.sleep(0.5)
    fleeif()
    after=waterseeds()
    log('water clusters',after)
    if len(after)>=2:
        ys=[c[1] for c in after]
        if max(ys)-min(ys)>12:
            log('LANE MISMATCH — aborting, needs reset')
            break
log('shuttle done',drv.pos())
# PHASE: cross test — navigate to x281 and push west at read rows around 283
nav_rows=[283,286,280,290,277]
for ty in nav_rows:
    fleeif()
    # position at x281 first
    for _ in range(60):
        x,y=drv.pos()
        if x is None:break
        if x<=282:break
        drv.osk('left',0.12)
    for _ in range(60):
        x,y=drv.pos()
        if y is None:break
        if abs(y-ty)<=1:break
        drv.osk('down' if y<ty else 'up',0.05)
    a=drv.pos()
    drv.osk('left',1.4)
    b=drv.pos()
    log('cross row',ty,a,'->',b)
    if b[0] is not None and b[0]<270:
        log('ON BRIDGE — pushing west end')
        drv.osk('left',1.6)
        c=drv.pos()
        log('west end',c)
        break
log('done',drv.pos(),drv.st().get('room_name'))
drv.shot()
