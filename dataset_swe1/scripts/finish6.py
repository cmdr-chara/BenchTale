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
def nav(tx,ty,maxit=100,tol=2,timeout=20):
    t0=time.time();last=None;stuck=0;jt=0
    for i in range(maxit):
        if time.time()-t0>timeout:log('nav timeout',tx,ty,drv.pos());return False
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
        p2=drv.pos()
        if p2==p:
            stuck+=1
            if stuck>=4:
                jt+=1
                if keys and keys[0] in ('left','right'):
                    perp=['down','up'][jt%2]
                else:
                    perp=['right','left'][jt%2]
                drv.osk(perp,.16)
                stuck=0
        else:stuck=0;last=p2
    return False
def hold(keys,sec):
    for k in keys:_os_key(k,True)
    time.sleep(sec)
    for k in keys:_os_key(k,False)
    time.sleep(.08)
log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
fleeif()
# Use the measured diagonal seam at the waterfall lip.
nav(518,202,tol=2,timeout=30)
log('at lip',drv.pos())
for attempt in range(5):
    fleeif()
    pre=drv.pos();hold(['up','right'],1.2);post=drv.pos()
    log('seam NE',attempt,pre,'->',post)
    if post[1] is not None and post[1]<150:break
    pre=drv.pos();hold(['up','left'],1.2);post=drv.pos()
    log('seam NW',attempt,pre,'->',post)
    if post[1] is not None and post[1]<150:break
# Now follow the vertical corridor north, staying near center/right.
for target in [(518,130),(510,110),(505,90),(502,76)]:
    if drv.st().get('room_name')!='room_water6':break
    ok=nav(*target,maxit=100,timeout=22)
    log('north target',target,'ok',ok,'pos',drv.pos(),'room',drv.st().get('room_name'))
st=drv.shot('runs/devin_swe1/w6_before_doora.png')
log('before door',st.get('room_name'),drv.pos())
# Push north and east in bounded alternating pulses until any transition.
for i in range(70):
    if drv.st().get('room_name')!='room_water6':break
    before=(drv.st().get('room_name'),drv.pos())
    p=drv.pos()
    if p[0] is not None:
        # closed-loop pixel homing: long horizontal presses oscillate past the
        # hidden 2px door seam, so correct x with tiny taps before pushing north.
        if p[0]>501:drv.osk('left',0.025)
        elif p[0]<499:drv.osk('right',0.025)
        else:
            hold(['up'],0.42)
            if i%5==4:drv.tap('z',0.08)
    log('doorpush',i,before,'->',drv.st().get('room_name'),drv.pos())
st=drv.shot('runs/devin_swe1/w6_exit_result.png')
log('FINAL',st.get('room_name'),drv.pos(),'hp',st.get('hp'),'kills',st.get('kills'),'plot',st.get('plot'),'objs',st.get('objs'))
