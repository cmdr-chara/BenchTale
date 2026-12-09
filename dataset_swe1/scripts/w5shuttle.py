import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle
drv.attach()

def fleeif():
    if drv.st().get('room_name')=='room_battle':
        for _ in range(16):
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

def verify_carry():
    # step to a neutral spot away from patch (south toward corridor junction)
    drv.steer(330,260,maxit=25)
    return carrying()

def dense_pick():
    """serpentine z-mash over the water5 patch region. Patch is around x340-420,y150-240 (world)."""
    rows=list(range(150,245,8))
    for rnd in range(4):
        if verify_carry():return True
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry():return True
            drv.steer(335,row,maxit=25)
            for _ in range(20):
                x,y=drv.pos()
                if x is None or x>425:break
                drv.osk('right',0.1)
                drv.tap('z',0.05)
            for _ in range(20):
                x,y=drv.pos()
                if x is None or x<335:break
                drv.osk('left',0.1)
                drv.tap('z',0.05)
    return verify_carry()

def throwwest():
    fleeif()
    # get to the jut tip (242,208) and face west
    drv.steer(281,208,maxit=40)
    for _ in range(25):
        x,y=drv.pos()
        if x is None:break
        if x<=243 and abs(y-208)<=1:break
        if abs(y-208)>1:drv.osk('down' if y<208 else 'up',0.06)
        elif x>243:drv.osk('left',0.07)
    print('jut pos',drv.pos(),'carrying',carrying(),flush=True)
    drv.osk('left',0.35);drv.osk('left',0.05)
    drv.tap('z',0.3)
    time.sleep(1.3)
    print('thrown, still carrying',carrying(),flush=True)

for rnd in range(4):
    fleeif()
    ok=dense_pick()
    print('rnd',rnd,'pick',ok,flush=True)
    if not ok:continue
    throwwest()

# test crossing at rows around 208
for row in (208,204,212,200,216):
    fleeif()
    drv.steer(281,row,maxit=40)
    for _ in range(20):
        x,y=drv.pos()
        if y is None or abs(y-row)<=1:break
        drv.osk('down' if y<row else 'up',0.06)
    drv.osk('left',2.2)
    b=drv.pos()
    print('cross row',row,'->',b,flush=True)
    if b[0] and b[0]<235:
        print('BRIDGE! west end reached')
        drv.osk('left',2.0)
        print('deep west',drv.pos())
        break
print('done',drv.pos(),drv.st().get('room_name'))
