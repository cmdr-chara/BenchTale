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

def sweep_pick():
    """zigzag z-mash sweep through patch region x185-245,y60-115 until carrying."""
    for attempt in range(6):
        fleeif()
        if carrying():return True
        # walk a zigzag lane through the patch with z taps
        rows=[70,85,100,115]
        randomize=attempt%2
        if randomize:rows=rows[::-1]
        for row in rows:
            drv.steer(185,row,maxit=25)
            # east across patch mashing z
            for _ in range(14):
                x,y=drv.pos()
                if x is None or x>245:break
                drv.osk('right',0.16)
                drv.tap('z',0.06)
                if carrying():return True
            drv.steer(245,row,maxit=15)
            for _ in range(14):
                x,y=drv.pos()
                if x is None or x<185:break
                drv.osk('left',0.16)
                drv.tap('z',0.06)
                if carrying():return True
    return carrying()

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
    print('thrown at',drv.pos(),'carrying now',carrying(),flush=True)

for rnd in range(4):
    fleeif()
    ok=sweep_pick()
    print('rnd',rnd,'pick',ok,'pos',drv.pos(),flush=True)
    throweast()
    # if still carrying after throw, the throw failed - retry once
    if carrying():
        print('still carrying - retry throw',flush=True)
        throweast()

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
        break
print('done',drv.pos(),drv.st().get('room_name'))
