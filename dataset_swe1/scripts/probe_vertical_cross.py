import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a): print(*a,flush=True)
def fleeif():
    if drv.ib(): drv.flee()
def nav(tx,ty,maxit=100,tol=2):
    for i in range(maxit):
        fleeif()
        p=drv.pos()
        if p[0] is None: time.sleep(0.2); continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        if abs(dx)>tol and abs(dy)>tol:
            drv.osk('right' if dx>0 else 'left',0.07);drv.osk('down' if dy>0 else 'up',0.07)
        elif abs(dx)>tol:drv.osk('right' if dx>0 else 'left',0.09)
        else:drv.osk('down' if dy>0 else 'up',0.09)
    return False
def way(points):
    for p in points:
        ok=nav(*p)
        log('way',p,'ok',ok,'pos',drv.pos())
        if not ok:return False
    return True
def boards():return drv.st().get('boards')
log('START',drv.pos(),boards())
# Return to row-346 artery, then north along x290 corridor.
way([(220,346),(290,346),(290,250)])
# Probe west penetration rows around the vertical bridge.
for row in [250,240,230,220,210,200,190,180,170]:
    fleeif()
    nav(290,row,maxit=70,tol=2)
    a=drv.pos()
    # press west in short pulses; record cap
    cap=a
    for k in range(12):
        fleeif()
        drv.osk('left',0.16)
        p=drv.pos()
        if p[0] is not None: cap=p
        if p[0] is not None and p[0]<=220: break
    log('westprobe row',row,'start',a,'cap',cap)
    if cap[0] is not None and cap[0]<=235:
        log('ON/THROUGH BRIDGE candidate row',row)
        break
# If on bridge/west side, try northwards and west/north route.
p=drv.pos()
log('postprobe',p,'room',drv.st().get('room_name'))
if p[0] is not None and p[0]<=235:
    for target in [(220,180),(220,160),(200,150),(180,140),(150,120),(115,90),(115,70)]:
        ok=nav(*target,maxit=100,tol=3)
        log('route target',target,'ok',ok,'pos',drv.pos(),'room',drv.st().get('room_name'))
        if drv.st().get('room_name')!='room_water5':break
    for i in range(10):
        if drv.st().get('room_name')!='room_water5':break
        drv.osk('up',0.3);time.sleep(0.1)
log('FINAL',drv.st().get('room_name'),drv.pos(),'boards',boards(),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'),'plot',drv.st().get('plot'))
