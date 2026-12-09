import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    if drv.ib():
        log('battle flee hp',drv.st().get('hp'))
        drv.flee();log('battle done',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
def nav(tx,ty,maxit=80,tol=2,timeout=16):
    t0=time.time()
    for i in range(maxit):
        if time.time()-t0>timeout:return False
        fleeif();p=drv.pos()
        if p[0] is None:time.sleep(.12);continue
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
    time.sleep(.07)
log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
fleeif()
# Start in the lower horizontal corridor east of the telescope shaft.
nav(560,307,tol=4,timeout=30)
log('scanbase',drv.pos())
# Dense east penetration scan: rows 250-340, coarse 3px lattice. If a row opens east past 660, it is a seam.
eastfinds=[]
for row in range(250,341,3):
    fleeif()
    nav(600,row,tol=2,timeout=13)
    pre=drv.pos();hold(['right'],1.0);post=drv.pos()
    log('eastrow',row,'pre',pre,'post',post,'room',drv.st().get('room_name'))
    if drv.st().get('room_name')!='room_water6':break
    if post[0] is not None and post[0]>662:
        eastfinds.append((row,post));log('EAST-FIND',row,post)
# North penetration scan east of telescope: columns 520-660 step 4.
northfinds=[]
if drv.st().get('room_name')=='room_water6':
    for col in range(520,661,4):
        for mode,keys in [('up',['up']),('ne',['up','right']),('nw',['up','left'])]:
            fleeif()
            nav(col,307,tol=2,timeout=13)
            pre=drv.pos();hold(keys,1.15);post=drv.pos()
            log('northcol',col,mode,'pre',pre,'post',post,'room',drv.st().get('room_name'))
            if drv.st().get('room_name')!='room_water6':break
            if post[1] is not None and post[1]<245:
                northfinds.append((col,mode,post));log('NORTH-FIND',col,mode,post)
        if drv.st().get('room_name')!='room_water6':break
st=drv.shot('runs/devin_swe1/w6_eastnorth_scan.png')
log('FINAL',st.get('room_name'),drv.pos(),'eastfinds',eastfinds,'northfinds',northfinds,'hp',st.get('hp'),'kills',st.get('kills'),'plot',st.get('plot'),'objs',st.get('objs'))
