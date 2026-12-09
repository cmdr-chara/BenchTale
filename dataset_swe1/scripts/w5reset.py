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

# 1. ring the bell blossom at ~(434,118) per prior confirmed reset
fleeif()
drv.steer(434,140,maxit=50)
drv.steer(434,118,maxit=40)
print('at blossom',drv.pos(),flush=True)
# interact a few times facing different directions
for f in ('up','left','right','up'):
    drv.osk(f,0.06)
    drv.tap('z',0.2)
    time.sleep(0.5)
    # dismiss any text
    for _ in range(6):
        s=drv.st()
        if not s.get('msg') or s.get('msg')=='':break
        drv.tap('z',0.15);time.sleep(0.4)
time.sleep(1.0)
# verify reset: scan - patch should have seeds, west water empty
drv.steer(390,200,maxit=30)
pp,cl=shuttle.scan()
print('post-reset clusters',sorted([(c[0],c[1]) for c in cl]),flush=True)
