import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle,nav
drv.attach()
def log(*a):print(*a,flush=True)
def scan():return shuttle.scan()
def verified_carry():
    nav.fleeif()
    drv.osk('right',0.8);time.sleep(0.3)
    pp,cl=scan()
    if pp[0] is None:return False
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<1100 for c in cl)
# PHASE 1: reentry reset
log('reset phase')
nav.nav(290,343,tol=6,timeout=60)
for i in range(150):
    nav.fleeif()
    x,y=drv.pos()
    if x is None:continue
    if drv.st().get('room_name')!='room_water5':break
    before=(x,y)
    if y>352:drv.osk('up',0.15)
    elif y<346:drv.osk('down',0.15)
    else:drv.osk('left',0.3)
    if drv.pos()==before:drv.osk('down' if (i//2)%2 else 'up',0.1)
for i in range(120):
    nav.fleeif()
    x,y=drv.pos()
    if x is None:continue
    if drv.st().get('room_name')=='room_water5':break
    before=drv.pos()
    drv.osk('right',0.3)
    if drv.pos()==before:drv.osk('down' if (i//2)%2 else 'up',0.12)
log('reset done',drv.pos(),drv.st().get('room_name'))
nav.nav(290,346,tol=5,timeout=60)
nav.nav(290,150,tol=6,timeout=60)
nav.nav(350,200,tol=10,timeout=30)
log('platform',drv.pos())
# PHASE 2: verified servo picks + strict throws
def servo_pick():
    for it in range(70):
        nav.fleeif()
        pp,cl=scan()
        if pp[0] is None:continue
        targets=[c for c in cl if c[0]>330]
        if not targets:return False
        t=min(targets,key=lambda c:(c[0]-pp[0])**2+(c[1]-pp[1])**2)
        dx=t[0]-pp[0];dy=t[1]-pp[1]
        dist=(dx*dx+dy*dy)**0.5
        if dist<30:
            f='right' if abs(dx)>abs(dy) and dx>0 else 'left' if abs(dx)>abs(dy) else 'down' if dy>0 else 'up'
            drv.osk(f,0.06);time.sleep(0.1);drv.tap('z',0.3);time.sleep(0.7)
            if verified_carry():return True
        else:
            keys=[]
            if dx>10:keys.append('right')
            elif dx<-10:keys.append('left')
            if dy>10:keys.append('down')
            elif dy<-10:keys.append('up')
            if keys:nav.diag(keys,0.15)
    return False
def strict_throw():
    for attempt in range(4):
        nav.nav(281,199,tol=1,timeout=25)
        x,y=drv.pos()
        if x and abs(x-281)<=1 and abs(y-199)<=1:break
    log('throw pos',drv.pos())
    drv.osk('left',0.12);time.sleep(0.12)
    drv.tap('z',0.35);time.sleep(1.8)
    ok=not verified_carry()
    log('throw','ok' if ok else 'FAIL')
    pp,cl=scan()
    log('water',[c for c in cl if c[0]<300])
    return ok
thrown=0
for n in range(4):
    if not servo_pick():log('PICK FAIL',n);break
    log('verified pick',n)
    if strict_throw():thrown+=1
log('thrown',thrown)
# PHASE 3: cross
for ty in range(190,211,2):
    nav.fleeif()
    for _ in range(70):
        x,y=drv.pos()
        if x is None:break
        if x<=242:break
        drv.osk('left',0.12)
    for _ in range(90):
        x,y=drv.pos()
        if y is None:break
        if abs(y-ty)<2:break
        if y<ty:drv.osk('down',0.03)
        else:drv.osk('up',0.03)
        time.sleep(0.03)
    a=drv.pos()
    drv.osk('left',1.5)
    b=drv.pos()
    log('cross',ty,a,'->',b)
    if b[0] is not None and b[0]<240:
        log('*** WEST OF PENINSULA row',ty)
        drv.osk('left',2.0)
        log('deep west',drv.pos())
        break
log('done',drv.pos())
drv.shot('runs/devin_swe1/masterend.png')
