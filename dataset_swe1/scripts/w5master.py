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
def bigclusters():
    pp,cl=scan()
    return [c for c in cl if c[2]>=100]
def navto(tx,ty,tol=5,maxi=200):
    for i in range(maxi):
        fleeif()
        x,y=drv.pos()
        if x is None:continue
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        before=(x,y)
        dx=tx-x;dy=ty-y
        if abs(dy)>tol and abs(dy)>abs(dx)+8:drv.osk('down' if dy>0 else 'up',0.28)
        elif abs(dx)>tol:drv.osk('right' if dx>0 else 'left',0.28)
        elif abs(dy)>tol:drv.osk('down' if dy>0 else 'up',0.28)
        if drv.pos()==before:
            if abs(dx)>abs(dy):drv.osk('down' if (i//2)%2 else 'up',0.12)
            else:drv.osk('right' if (i//2)%2 else 'left',0.12)
    return False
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
def align298():
    # coarse then fine — coarse with bigger taps to y296-300, then fine to exactly 298
    for _ in range(120):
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
    for _ in range(70):
        x,y=drv.pos()
        if x is None:break
        if x<=282:break
        drv.osk('left',0.12)
    if not align298():
        log('align fail',drv.pos())
    x,y=drv.pos()
    log('throw pos',x,y)
    if not carrying():
        log('no carry');return False
    drv.osk('left',0.1)
    time.sleep(0.08)
    drv.tap('z',0.3);time.sleep(1.6)
    ok=(carrying()==False)
    log('throw','ok' if ok else 'FAIL','at',x,y)
    return ok
# PHASE 1: reentry reset
log('phase1 reset')
navto(290,343,tol=6)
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
for i in range(120):
    fleeif()
    x,y=drv.pos()
    if x is None:continue
    if drv.st().get('room_name')=='room_water5':break
    before=(x,y)
    drv.osk('right',0.3)
    if drv.pos()==before:drv.osk('down' if (i//2)%2 else 'up',0.12)
log('reset done',drv.pos(),drv.st().get('room_name'))
# PHASE 2: return east+up
for i in range(200):
    fleeif()
    x,y=drv.pos()
    if x is None:continue
    if x>=285 and y<=352:break
    before=(x,y)
    if y>352:drv.osk('up',0.15)
    elif y<346:drv.osk('down',0.15)
    else:drv.osk('right',0.3)
    if drv.pos()==before:drv.osk('down' if (i//2)%2 else 'up',0.1)
navto(350,200,tol=10)
log('back on platform',drv.pos())
# PHASE 3: 4 seeds with per-throw lane verification
laney=None
ok=True
for n in range(4):
    fleeif()
    if not dense_pick():
        log('PICK FAIL',n);ok=False;break
    log('picked',n)
    if not throw298():
        log('THROW FAIL',n);ok=False;break
    fleeif()
    ws=[c for c in bigclusters() if c[0]<300]
    log('water big clusters',ws)
    if len(ws)>=2:
        ys=[c[1] for c in ws]
        if max(ys)-min(ys)>12:
            log('TRUE LANE MISMATCH abort');ok=False;break
if ok:
    log('ALL 4 THROWN — cross test')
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
            log('ON BRIDGE!! west end push')
            drv.osk('left',1.8)
            log('deep west',drv.pos())
            break
log('DONE',drv.pos(),drv.st().get('room_name'))
drv.shot()
