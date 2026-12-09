import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    if drv.ib():
        log('battle flee hp',drv.st().get('hp'));drv.flee();log('battle done',drv.pos(),'hp',drv.st().get('hp'))
def nav(tx,ty,maxit=90,tol=2,timeout=18):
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
    time.sleep(.08)
log('START',drv.st().get('room_name'),drv.pos())
fleeif()
nav(521,205,tol=2,timeout=25)
log('at upper cap',drv.pos())
st=drv.shot('runs/devin_swe1/w6_uppercap.png')
log('shot upper',st.get('room_name'),drv.pos())
# Scan east/west penetration at rows near cap, with and without upward drift.
for row in [202,205,208,211,214,217,220,223,226,230,235,240]:
    fleeif()
    nav(521,row,tol=1,timeout=12)
    for keys,label in [(['left'],'west'),(['right'],'east'),(['up','left'],'nw'),(['up','right'],'ne')]:
        fleeif()
        nav(521,row,tol=1,timeout=10)
        pre=drv.pos();hold(keys,1.0);post=drv.pos()
        log('upperprobe row',row,label,'pre',pre,'post',post,'room',drv.st().get('room_name'))
        if drv.st().get('room_name')!='room_water6':break
    if drv.st().get('room_name')!='room_water6':break
# Scan north caps across columns in the newly found vertical band.
if drv.st().get('room_name')=='room_water6':
    for col in [482,485,488,491,494,497,500,503,506,509,512,515,518,521,524,527,530]:
        fleeif()
        nav(col,220,tol=1,timeout=12)
        pre=drv.pos();hold(['up'],1.1);post=drv.pos()
        log('ncap col',col,'pre',pre,'post',post,'room',drv.st().get('room_name'))
        if drv.st().get('room_name')!='room_water6':break
st=drv.shot('runs/devin_swe1/w6_upperprobe_end.png')
log('FINAL',st.get('room_name'),drv.pos(),'hp',st.get('hp'),'kills',st.get('kills'),'plot',st.get('plot'),'objs',st.get('objs'))
