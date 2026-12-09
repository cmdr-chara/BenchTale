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
    if pp[0] is None:return None
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)

# reset with bell
fleeif()
drv.steer(431,130,maxit=40)
drv.steer(434,90,maxit=30)
drv.osk('up',1.0);drv.osk('up',0.1)
drv.tap('z',0.3);time.sleep(1.0)
for _ in range(6):
    if not drv.st().get('msg'):break
    drv.tap('z',0.15);time.sleep(0.4)
print('reset done',flush=True)

def verify_carry():
    drv.steer(400,290,maxit=16)
    return carrying()

def fast_pick():
    rows=list(range(150,245,9))
    for rnd in range(2):
        if rnd%2:rows=rows[::-1]
        for row in rows:
            if verify_carry():return True
            drv.steer(342,row,maxit=16)
            for _ in range(16):
                x,y=drv.pos()
                if x is None or x>425:break
                drv.osk('right',0.09);drv.tap('z',0.04)
            for _ in range(16):
                x,y=drv.pos()
                if x is None or x<342:break
                drv.osk('left',0.09);drv.tap('z',0.04)
    return verify_carry()

ROW=240
def throw_at_row():
    fleeif()
    # stand east bank x~280 edge, exactly ROW
    drv.steer(340,ROW,maxit=35)
    for _ in range(30):
        x,y=drv.pos()
        if x is None:break
        if x<=281 and y==ROW:break
        if y!=ROW:drv.osk('down' if y<ROW else 'up',0.06)
        elif x>281:drv.osk('left',0.06)
    pos=drv.pos()
    drv.osk('left',0.3);drv.osk('left',0.05)
    if not carrying():
        print('no carry at throw',flush=True);return False
    drv.tap('z',0.3)
    time.sleep(1.3)
    drv.osk('right',0.9)
    time.sleep(0.3)
    ok=carrying()==False
    print('throw@'+str(ROW),'ok' if ok else 'FAIL',pos,flush=True)
    return ok

for rnd in range(4):
    fleeif()
    if not fast_pick():
        print('rnd',rnd,'no pick',flush=True)
        continue
    throw_at_row()

# cross at ROW exactly
fleeif()
drv.steer(340,ROW,maxit=30)
for _ in range(25):
    x,y=drv.pos()
    if y is None or y==ROW:break
    drv.osk('down' if y<ROW else 'up',0.06)
a=drv.pos()
drv.osk('left',2.2)
b=drv.pos()
print('cross@'+str(ROW),a,'->',b,flush=True)
if b[0] and b[0]<270:
    drv.osk('left',2.5)
    print('west end',drv.pos(),flush=True)
    # probe stepping off west edge
    for dy in (0,-20,20,-40,40):
        target=ROW+dy
        x,y=drv.pos()
        if x is None:break
        for _ in range(15):
            x,y=drv.pos()
            if y is None or y==target:break
            drv.osk('down' if y<target else 'up',0.05)
        a=drv.pos()
        drv.osk('left',1.2)
        b=drv.pos()
        print('off-west y',target,a,'->',b,flush=True)
        if b[0] and b[0]<190:
            print('WEST BANK REACHED!')
            break
print('done',drv.pos(),drv.st().get('room_name'))
