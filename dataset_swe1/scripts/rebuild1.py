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

def gopick():
    """servo to nearest seed cluster and z-mash pick. True if picked."""
    for it in range(50):
        fleeif()
        pp,cl=shuttle.scan()
        if pp[0] is None or not cl:
            time.sleep(0.2);continue
        t=min(cl,key=lambda c:(c[0]-pp[0])**2+(c[1]-pp[1])**2)
        dx,dy=t[0]-pp[0],t[1]-pp[1]
        d=(dx*dx+dy*dy)**.5
        if d<20:
            # z-mash all facings
            for f in ('up','left','down','right'):
                drv.osk(f,0.05);drv.tap('z',0.12)
            time.sleep(0.3)
            pp2,cl2=shuttle.scan()
            gone=not any(abs(c[0]-t[0])<18 and abs(c[1]-t[1])<18 for c in cl2)
            if gone:return True
            # maybe picked but carried seed now near player - also count decrease
            if len(cl2)<len(cl):return True
        else:
            if abs(dx)>5:drv.osk('right' if dx>0 else 'left',min(0.25,abs(dx)/150))
            if abs(dy)>5:drv.osk('down' if dy>0 else 'up',min(0.25,abs(dy)/150))
        time.sleep(0.12)
    return False

def throweast():
    fleeif()
    drv.steer(258,123,maxit=60)
    for _ in range(20):
        x,y=drv.pos()
        if x is None:break
        if x>=256 and abs(y-123)<=1:break
        if abs(y-123)>1:drv.osk('down' if y<123 else 'up',0.06)
        elif x<256:drv.osk('right',0.07)
    drv.osk('right',0.35);drv.osk('right',0.05)
    drv.tap('z',0.3)
    time.sleep(1.2)
    print('thrown at',drv.pos(),flush=True)

for rnd in range(4):
    fleeif()
    ok=gopick()
    print('rnd',rnd,'pick',ok,'pos',drv.pos(),flush=True)
    throweast()

# test crossing at rows 123-144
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
        drv.osk('right',2.0)
        print('final',drv.pos(),drv.st().get('room_name'))
        break
print('done',drv.pos(),drv.st().get('room_name'))
