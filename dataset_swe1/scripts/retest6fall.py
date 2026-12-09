import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    if drv.ib():drv.flee()
def nav(tx,ty,maxit=100,tol=2,timeout=25):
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
log('START',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'))
# Return up the vertical inlet using the y202 diagonal lip.
nav(521,250,tol=3,timeout=35)
nav(518,202,tol=2,timeout=20)
hold(['up','right'],1.1)
log('after seam',drv.pos())
for target in [(510,120),(503,90),(500,82)]:
    nav(*target,maxit=100,timeout=18)
    log('target',target,drv.pos())
# Test straight and diagonal penetration at y82 now that plot=108.
for mode,keys in [('up',['up']),('nw',['up','left']),('ne',['up','right'])]:
    nav(500,92,tol=2,timeout=15)
    pre=drv.pos();hold(keys,2.0);post=drv.pos()
    log('falltest',mode,pre,'->',post,'room',drv.st().get('room_name'))
    if drv.st().get('room_name')!='room_water6':break
# Also try z once at the lip in case the echo made it interactive.
if drv.st().get('room_name')=='room_water6':
    drv.osk('up',.06);time.sleep(.1);drv.tap('z',.12);time.sleep(.8)
    st=drv.shot('runs/devin_swe1/w6_fall_after108.png')
    log('zfall dialogue',st.get('dialogue'),'interact',st.get('interact'),'pos',drv.pos())
log('FINAL',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'),'plot',drv.st().get('plot'),'objs',drv.st().get('objs'))
