import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle
drv.attach()

def fleeif():
    if drv.st().get('room_name')=='room_battle':
        for _ in range(14):
            if drv.st().get('room_name')!='room_battle':break
            drv.tap('z',0.2);time.sleep(0.3)
            drv.tap('x',0.1)
            drv.osk('right',0.05);drv.osk('right',0.05);drv.osk('right',0.05)
            drv.tap('z',0.15);time.sleep(0.2)
            drv.osk('down',0.06);drv.tap('z',0.15);time.sleep(0.4)

def carrying():
    pp,cl=shuttle.scan()
    if pp[0] is None:return False
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)

def servo_pick():
    """servo precisely onto nearest patch seed with cluster tracking, z-mash on top."""
    for it in range(60):
        fleeif()
        pp,cl=shuttle.scan()
        if pp[0] is None:time.sleep(0.2);continue
        px,py=drv.pos()
        # patch seeds are the ones NOT near player; nearest cluster overall
        far=[c for c in cl if (c[0]-pp[0])**2+(c[1]-pp[1])**2>=900]
        if not far:
            # nothing but maybe-carried: verify away
            drv.steer(230,140,maxit=20)
            if carrying():return True
            # else scan again
            continue
        t=min(far,key=lambda c:(c[0]-pp[0])**2+(c[1]-pp[1])**2)
        dx,dy=t[0]-pp[0],t[1]-pp[1]
        d=(dx*dx+dy*dy)**.5
        if d<16:
            for f in ('up','left','down','right','up'):
                drv.osk(f,0.05);drv.tap('z',0.14)
            time.sleep(0.3)
            drv.steer(230,140,maxit=20)
            if carrying():return True
        else:
            if abs(dx)>4:drv.osk('right' if dx>0 else 'left',min(0.22,abs(dx)/160))
            if abs(dy)>4:drv.osk('down' if dy>0 else 'up',min(0.22,abs(dy)/160))
        time.sleep(0.1)
    return False

ok=servo_pick()
print('pick',ok,'pos',drv.pos(),flush=True)
if ok:
    fleeif()
    drv.steer(258,123,maxit=60)
    for _ in range(20):
        x,y=drv.pos()
        if x is None:break
        if x>=256 and abs(y-123)<=1:break
        if abs(y-123)>1:drv.osk('down' if y<123 else 'up',0.06)
        elif x<256:drv.osk('right',0.07)
    print('throwspot carrying',carrying(),flush=True)
    drv.osk('right',0.35);drv.osk('right',0.05)
    drv.tap('z',0.3)
    time.sleep(1.2)
    print('thrown, still carrying',carrying(),flush=True)

for row in (123,130,137,144):
    fleeif()
    drv.steer(200,row,maxit=40)
    for _ in range(20):
        x,y=drv.pos()
        if y is None or abs(y-row)<=1:break
        drv.osk('down' if y<row else 'up',0.06)
    drv.osk('right',2.5)
    b=drv.pos()
    print('cross row',row,'->',b,flush=True)
    if b[0] and b[0]>280:
        print('CROSSED at row',row)
        drv.osk('right',2.5)
        print('deep',drv.pos(),drv.st().get('room_name'))
        break
print('done',drv.pos(),drv.st().get('room_name'))
