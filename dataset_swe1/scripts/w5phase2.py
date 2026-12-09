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
def navto(tx,ty,tol=4,maxi=220):
    for i in range(maxi):
        fleeif()
        x,y=drv.pos()
        if x is None:continue
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        before=(x,y)
        dx=tx-x;dy=ty-y
        if abs(dy)>tol and abs(dy)>abs(dx)+8:drv.osk('down' if dy>0 else 'up',0.28)
        elif abs(dx)>tol:drv.osk('right' if dx>0 else 'left',0.28)
        elif abs(dy)>tol:drv.osk('down' if dy>0 else 'up',0.28)
        if drv.pos()==before:
            if abs(dx)>abs(dy):drv.osk('down' if (i//2)%2 else 'up',0.12)
            else:drv.osk('right' if (i//2)%2 else 'left',0.12)
    return False
# PHASE 2A: from west strip back east along y346-352 to corridor x290, up to platform
log('pos',drv.pos())
for i in range(200):
    fleeif()
    x,y=drv.pos()
    if x is None:continue
    if x>=285 and y<=352:log('at corridor',x,y);break
    before=(x,y)
    if y>352:drv.osk('up',0.15)
    elif y<346:drv.osk('down',0.15)
    else:drv.osk('right',0.3)
    if drv.pos()==before:drv.osk('down' if (i//2)%2 else 'up',0.1)
log('now',drv.pos())
navto(290,200,tol=8)
log('platform mid',drv.pos())
# PHASE 2B: verify patch has 4 seeds — scan
pp,cl=shuttle.scan()
log('scan',pp,cl)
