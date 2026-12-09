import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    if drv.ib():
        log('battle fleeing at hp',drv.st().get('hp'))
        drv.flee();log('battle done room',drv.st().get('room_name'),'pos',drv.pos(),'hp',drv.st().get('hp'))
def nav(tx,ty,maxit=90,tol=2,timeout=20):
    t0=time.time()
    for i in range(maxit):
        if time.time()-t0>timeout:return False
        fleeif();p=drv.pos()
        if p[0] is None:time.sleep(.13);continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        keys=[]
        if dx>tol:keys.append('right')
        elif dx<-tol:keys.append('left')
        if dy>tol:keys.append('down')
        elif dy<-tol:keys.append('up')
        for k in keys:drv.osk(k,.045 if len(keys)>1 else .065)
    return False
def hold(keys,sec):
    for k in keys:_os_key(k,True)
    time.sleep(sec)
    for k in keys:_os_key(k,False)
    time.sleep(.08)
log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
fleeif()
# Get back into the vertical inlet if needed, then dense-scan north penetration across its full width.
if drv.st().get('room_name')!='room_water6':
    log('FATAL wrong room');sys.exit(1)
nav(480,250,maxit=120,timeout=30)
finds=[]
for col in range(430,546,3):
    fleeif()
    ok=nav(col,105,tol=2,timeout=15)
    a=drv.pos()
    best=a;bestkeys='up'
    for keys,label in [(['up'],'up'),(['up','left'],'upleft'),(['up','right'],'upright')]:
        fleeif()
        nav(col,100,tol=2,timeout=10)
        pre=drv.pos()
        hold(keys,0.75)
        post=drv.pos()
        room=drv.st().get('room_name')
        log('ncol',col,label,'nav',ok,'pre',pre,'post',post,'room',room)
        if room!='room_water6':
            log('ROOMCHANGE during',col,label);break
        if post[1] is not None and (best[1] is None or post[1]<best[1]):best=post;bestkeys=label
    if drv.st().get('room_name')!='room_water6':break
    if best[1] is not None and best[1]<80:
        finds.append((col,best,bestkeys));log('NORTH-FIND',col,best,bestkeys)
log('scan complete finds',finds,'pos',drv.pos())
# Also scan horizontal penetration along waterline rows in case the passage is sideways behind the falls.
for row in [82,85,88,91,94,97,100,105,110]:
    for side in ['left','right']:
        fleeif()
        nav(480,row,tol=2,timeout=15)
        pre=drv.pos();hold([side],1.0);post=drv.pos()
        log('sidescan row',row,side,'pre',pre,'post',post,'room',drv.st().get('room_name'))
        if drv.st().get('room_name')!='room_water6':break
    if drv.st().get('room_name')!='room_water6':break
st=drv.shot('runs/devin_swe1/w6_fallscan_end.png')
log('FINAL',st.get('room_name'),drv.pos(),'hp',st.get('hp'),'kills',st.get('kills'),'plot',st.get('plot'),'objs',st.get('objs'))
