import sys,time,json
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a): print(*a,flush=True)
def nav(tx,ty,maxit=90,tol=2):
    for i in range(maxit):
        if drv.ib(): drv.flee()
        p=drv.pos()
        if p[0] is None: time.sleep(0.2); continue
        dx=tx-p[0]; dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol: return True
        if abs(dx)>tol and abs(dy)>tol:
            drv.osk('right' if dx>0 else 'left',0.07); drv.osk('down' if dy>0 else 'up',0.07)
        elif abs(dx)>tol: drv.osk('right' if dx>0 else 'left',0.09)
        else: drv.osk('down' if dy>0 else 'up',0.09)
    return False
log('start',drv.st().get('room_name'),drv.pos(),drv.st().get('boards'))
# Leave bridgepuzz1 west, then come back through water4's east door. Bounded every wait.
if drv.st().get('room_name')=='room_water_bridgepuzz1':
    nav(40,144,maxit=100)
    t0=time.time()
    while time.time()-t0<25:
        if drv.st().get('room_name')!='room_water_bridgepuzz1': break
        drv.osk('left',0.45)
        if drv.ib(): drv.flee()
    log('after west',drv.st().get('room_name'),drv.pos())
if drv.st().get('room_name')=='room_water4':
    # steer to the east corridor row, then press east until the door transition.
    nav(430,263,maxit=120)
    t0=time.time()
    while time.time()-t0<35:
        if drv.st().get('room_name')=='room_water_bridgepuzz1': break
        if drv.ib(): drv.flee()
        before=drv.pos()
        drv.osk('right',0.5)
        after=drv.pos()
        if before==after:
            drv.osk('down' if int(time.time()*2)%2 else 'up',0.18)
    log('after east',drv.st().get('room_name'),drv.pos(),drv.st().get('boards'))
s=drv.st()
log('final',s.get('room_name'),drv.pos(),s.get('boards'),'hp',s.get('hp'),'kills',s.get('kills'))
if s.get('room_name')!='room_water_bridgepuzz1':
    log('RESET FAILED'); sys.exit(1)
