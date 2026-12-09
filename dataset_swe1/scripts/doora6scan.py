import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    if drv.ib():drv.flee()
def nav(tx,ty,maxit=80,tol=1,timeout=18):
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
def hold(k,sec):
    _os_key(k,True);time.sleep(sec);_os_key(k,False);time.sleep(.12)
log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
# Systematic east-door rows. Reposition slightly west each time so the east press crosses the trigger row.
for row in [69,72,75,78,81,84,87,90,94,100]:
    if drv.st().get('room_name')!='room_water6':break
    ok=nav(488,row,tol=1,timeout=20)
    a=drv.pos()
    hold('right',1.2)
    b=drv.pos()
    log('eastrow',row,'nav',ok,'start',a,'end',b,'room',drv.st().get('room_name'))
    if drv.st().get('room_name')!='room_water6':break
# If still inside, try north lip rows at x500-518.
if drv.st().get('room_name')=='room_water6':
    for col in [488,494,500,506,512,518]:
        ok=nav(col,86,tol=1,timeout=20)
        a=drv.pos();hold('up',0.8);b=drv.pos()
        log('northcol',col,'nav',ok,'start',a,'end',b,'room',drv.st().get('room_name'))
        if drv.st().get('room_name')!='room_water6':break
st=drv.shot('runs/devin_swe1/w6_door_scan.png')
log('FINAL',st.get('room_name'),drv.pos(),'hp',st.get('hp'),'kills',st.get('kills'),'plot',st.get('plot'),'objs',st.get('objs'))
