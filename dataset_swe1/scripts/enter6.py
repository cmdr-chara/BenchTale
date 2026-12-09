import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a): print(*a,flush=True)
def fleeif():
    if drv.ib(): drv.flee()
def nav(tx,ty,maxit=90,tol=3,timeout=30,wiggle=True):
    t0=time.time();last=None;stuck=0
    for i in range(maxit):
        if time.time()-t0>timeout: log('nav TIMEOUT',tx,ty,'pos',drv.pos());return False
        fleeif(); p=drv.pos()
        if p[0] is None: time.sleep(0.15); continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        keys=[]
        if dx>tol:keys.append('right')
        elif dx<-tol:keys.append('left')
        if dy>tol:keys.append('down')
        elif dy<-tol:keys.append('up')
        for k in keys: drv.osk(k,0.065 if len(keys)>1 else 0.09)
        if p==last: stuck+=1
        else: stuck=0
        last=p
        if wiggle and stuck==8:
            log('stuck',p,'target',tx,ty)
            # small perpendicular wiggle; do not wiggle downward near doors
            if keys and keys[0] in ('left','right'): drv.osk('up',0.12)
            else: drv.osk('right',0.10);drv.osk('left',0.10)
            stuck=0
    log('nav MAXIT',tx,ty,'pos',drv.pos());return False
log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
# If in water5, retrace proven doorC route.
if drv.st().get('room_name')=='room_water5':
    for target in [(122,121),(113,97),(113,82),(113,73)]:
        ok=nav(*target,maxit=90,timeout=28)
        log('return target',target,'ok',ok,'pos',drv.pos(),'room',drv.st().get('room_name'))
    for i in range(10):
        if drv.st().get('room_name')!='room_water5':break
        drv.osk('up',0.35);time.sleep(0.1)
        log('doorpush',i,drv.st().get('room_name'),drv.pos())
log('after return',drv.st().get('room_name'),drv.pos())
# In water6: climb out of the entry shaft before trying east.
if drv.st().get('room_name')=='room_water6':
    for target in [(110,310),(110,295),(150,295),(220,295),(300,295),(390,295),(440,295)]:
        ok=nav(*target,maxit=90,timeout=30)
        log('w6 target',target,'ok',ok,'pos',drv.pos(),'room',drv.st().get('room_name'))
        if drv.st().get('room_name')!='room_water6':break
    st=drv.shot('runs/devin_swe1/w6_east_probe.png')
    log('shot state',st.get('room_name'),drv.pos())
log('FINAL',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'),'plot',drv.st().get('plot'),'objs',drv.st().get('objs'))
