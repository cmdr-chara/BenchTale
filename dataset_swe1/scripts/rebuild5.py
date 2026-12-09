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

def verify_carry():
    drv.steer(232,142,maxit=25)
    return carrying()

picked=False
for rnd in range(4):
    fleeif()
    if verify_carry():
        print('already carrying',flush=True)
        picked=True
        break
    # dense serpentine z-mash over patch region x172-250, y58-118
    rows=list(range(58,120,7))
    if rnd%2:rows=rows[::-1]
    for row in rows:
        if verify_carry():
            print('picked at row',row,flush=True)
            picked=True
            break
        drv.steer(175,row,maxit=25)
        # east pass
        for _ in range(20):
            x,y=drv.pos()
            if x is None or x>250:break
            drv.osk('right',0.1)
            drv.tap('z',0.05)
        # west pass next row happens via loop steer; also z-mash west
        for _ in range(20):
            x,y=drv.pos()
            if x is None or x<175:break
            drv.osk('left',0.1)
            drv.tap('z',0.05)
    if picked:break

print('final pick state',verify_carry(),flush=True)
if verify_carry():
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
        print('CROSSED')
        drv.osk('right',2.5)
        print('deep',drv.pos(),drv.st().get('room_name'))
        break
print('done',drv.pos(),drv.st().get('room_name'))
