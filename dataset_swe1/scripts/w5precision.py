import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,shuttle
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    for _ in range(30):
        if drv.st().get('room_name')!='room_battle':return True
        drv.tap('z',0.2);time.sleep(0.3)
        drv.tap('x',0.1)
        drv.osk('right',0.05);drv.osk('right',0.05);drv.osk('right',0.05)
        drv.tap('z',0.15);time.sleep(0.2)
        drv.osk('down',0.06);drv.tap('z',0.15);time.sleep(0.5)
    return False
def carrying():
    pp,cl=shuttle.scan()
    if pp[0] is None:return None
    return any((c[0]-pp[0])**2+(c[1]-pp[1])**2<900 for c in cl)
def navto(tx,ty,tol=4,maxi=200):
    for i in range(maxi):
        fleeif()
        x,y=drv.pos()
        if x is None:continue
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        before=(x,y)
        dx=tx-x;dy=ty-y
        if abs(dy)>tol and abs(dy)>=abs(dx):drv.osk('down' if dy>0 else 'up',0.28)
        elif abs(dx)>tol:drv.osk('right' if dx>0 else 'left',0.28)
        else:drv.osk('down' if dy>0 else 'up',0.15)
        if drv.pos()==before:
            if abs(dx)>abs(dy):drv.osk('down' if (i//2)%2 else 'up',0.12)
            else:drv.osk('right' if (i//2)%2 else 'left',0.12)
    return False
# PHASE 1: reentry reset — navigate down corridor to y346-352, west out doorB, re-enter east
log('phase1 reset navigation')
navto(290,343,tol=6)
# west along bottom bypass to x<20
for i in range(150):
    fleeif()
    x,y=drv.pos()
    if x is None:continue
    if drv.st().get('room_name')!='room_water5':break
    before=(x,y)
    if y>352:drv.osk('up',0.15)
    elif y<346:drv.osk('down',0.15)
    else:drv.osk('left',0.3)
    if drv.pos()==before:drv.osk('down' if (i//2)%2 else 'up',0.1)
log('exited?',drv.pos(),drv.st().get('room_name'))
# re-enter east through bridgepuzz1
for i in range(120):
    fleeif()
    x,y=drv.pos()
    if x is None:continue
    if drv.st().get('room_name')=='room_water5':log('RE-ENTERED',x,y);break
    before=(x,y)
    drv.osk('right',0.3)
    if drv.pos()==before:drv.osk('down' if (i//2)%2 else 'up',0.12)
log('now',drv.pos(),drv.st().get('room_name'))
