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

# 1. exit west: down corridor, west through lower level to doorB
fleeif()
drv.steer(290,250,maxit=50)
drv.steer(290,342,maxit=60)
print('at corridor bottom',drv.pos(),flush=True)
# west along row 342-360 to x0
fleeif()
drv.steer(100,350,maxit=50)
drv.osk('left',3.0)
print('west exit probe',drv.pos(),drv.st().get('room_name'),flush=True)
# if room changed, re-enter east
for _ in range(20):
    if drv.st().get('room_name')!='room_water5':break
    drv.osk('left',0.5)
    time.sleep(0.3)
print('room now',drv.st().get('room_name'),flush=True)
# re-enter east
for _ in range(25):
    if drv.st().get('room_name')=='room_water5':break
    drv.osk('right',0.5)
    time.sleep(0.3)
print('back in',drv.st().get('room_name'),drv.pos(),flush=True)
# return up to platform
fleeif()
drv.steer(290,342,maxit=60)
fleeif()
drv.steer(290,250,maxit=50)
print('on platform',drv.pos(),flush=True)
# scan seed state
drv.steer(390,200,maxit=25)
pp,cl=shuttle.scan()
print('clusters',sorted([(c[0],c[1]) for c in cl]),flush=True)
