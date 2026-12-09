import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    if drv.ib():drv.flee()
def nav(tx,ty,maxit=70,tol=1,timeout=12):
    t0=time.time()
    for i in range(maxit):
        if time.time()-t0>timeout:return False
        fleeif();p=drv.pos()
        if p[0] is None:time.sleep(.1);continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        keys=[]
        if dx>tol:keys.append('right')
        elif dx<-tol:keys.append('left')
        if dy>tol:keys.append('down')
        elif dy<-tol:keys.append('up')
        for k in keys:drv.osk(k,.035 if len(keys)>1 else .05)
    return False
def hold(keys,sec):
    for k in keys:_os_key(k,True)
    time.sleep(sec)
    for k in keys:_os_key(k,False)
    time.sleep(.08)
log('START',drv.st().get('room_name'),drv.pos())
fleeif()
nav(482,100,tol=2,timeout=18)
results=[]
for col in [482,485,488,491,494,497,500,503,506,509,512,515,518]:
    for mode,keys in [('up',['up']),('nw',['up','left']),('ne',['up','right'])]:
        fleeif()
        ok=nav(col,100,tol=1,timeout=8)
        pre=drv.pos()
        hold(keys,1.0)
        post=drv.pos()
        room=drv.st().get('room_name')
        log('test',col,mode,'nav',ok,'pre',pre,'post',post,'room',room)
        results.append((col,mode,pre,post,room))
        if room!='room_water6':break
    if drv.st().get('room_name')!='room_water6':break
# sustained diagonal wall-rub at both ends, in case a one-cell seam needs sliding alignment
if drv.st().get('room_name')=='room_water6':
    for start,keys,label in [((482,90),['up','right'],'NE-rub'),((518,90),['up','left'],'NW-rub'),((500,90),['up','right'],'centerNE'),((500,90),['up','left'],'centerNW')]:
        nav(*start,tol=2,timeout=12)
        pre=drv.pos();hold(keys,4.0);post=drv.pos()
        log('sustained',label,pre,'->',post,'room',drv.st().get('room_name'))
        if drv.st().get('room_name')!='room_water6':break
st=drv.shot('runs/devin_swe1/w6_seamtest.png')
log('FINAL',st.get('room_name'),drv.pos(),'hp',st.get('hp'),'kills',st.get('kills'),'plot',st.get('plot'))
