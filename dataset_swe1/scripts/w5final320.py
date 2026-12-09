import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle
drv.attach()
def log(*a):print(*a,flush=True)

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

def servo_pick():
    """servo to nearest EAST-ish cluster (patch), z-mash when close, verify carry after stepping away."""
    for it in range(45):
        fleeif()
        pp,cl=shuttle.scan()
        if pp[0] is None:time.sleep(0.2);continue
        # targets: exclude near-player (carried) and far-west (parked)
        cands=[c for c in cl if (c[0]-pp[0])**2+(c[1]-pp[1])**2>=900 and c[0]>pp[0]-60]
        if not cands:
            # verify if carrying
            drv.steer(400,300,maxit=10)
            if carrying():return True
            time.sleep(0.2);continue
        t=min(cands,key=lambda c:(c[0]-pp[0])**2+(c[1]-pp[1])**2)
        dx,dy=t[0]-pp[0],t[1]-pp[1]
        d=(dx*dx+dy*dy)**.5
        if d<16:
            for f in ('up','left','down','right'):
                drv.osk(f,0.05);drv.tap('z',0.12)
            time.sleep(0.3)
            drv.osk('down',0.4)
            time.sleep(0.3)
            if carrying():
                log('pick confirmed iter',it)
                return True
        else:
            if abs(dx)>4:drv.osk('right' if dx>0 else 'left',min(0.2,abs(dx)/160))
            if abs(dy)>4:drv.osk('down' if dy>0 else 'up',min(0.2,abs(dy)/160))
        time.sleep(0.1)
    return carrying()

def throw_row():
    fleeif()
    for _ in range(30):
        x,y=drv.pos()
        if x is None:break
        if x<=281 and y in (319,320,321,322):break
        if y<319:drv.osk('down',0.06)
        elif y>322:drv.osk('up',0.06)
        elif x>281:drv.osk('left',0.06)
        else:drv.osk('up' if y>320 else 'down',0.03)
    pos=drv.pos()
    drv.osk('left',0.3);drv.osk('left',0.05)
    if not carrying():
        log('no carry at throw');return False
    drv.tap('z',0.3);time.sleep(1.4)
    # walk away east then verify deployment
    drv.osk('right',1.0);time.sleep(0.3)
    ok=carrying()==False
    log('throw','ok' if ok else 'FAIL',pos)
    return ok

for rnd in range(3):
    fleeif()
    ok=servo_pick()
    log('rnd',rnd,'pick',ok)
    if not ok:continue
    throw_row()

# crossing test at y320
fleeif()
for _ in range(25):
    x,y=drv.pos()
    if y is None or y in (319,320,321,322):break
    drv.osk('down' if y<320 else 'up',0.05)
a=drv.pos()
drv.osk('left',2.5)
b=drv.pos()
log('cross@320',a,'->',b)
if b[0] and b[0]<270:
    drv.osk('left',2.0)
    log('deep west',drv.pos())
    drv.shot()
log('done',drv.pos(),drv.st().get('room_name'))
