import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    if drv.ib():
        log('battle start hp',drv.st().get('hp'))
        drv.flee();log('battle end hp',drv.st().get('hp'),'pos',drv.pos())
def nav(tx,ty,maxit=110,tol=3,timeout=30):
    t0=time.time();last=None;stuck=0
    for i in range(maxit):
        if time.time()-t0>timeout:log('nav TIMEOUT',tx,ty,'pos',drv.pos());return False
        fleeif();p=drv.pos()
        if p[0] is None:time.sleep(.15);continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        keys=[]
        if dx>tol:keys.append('right')
        elif dx<-tol:keys.append('left')
        if dy>tol:keys.append('down')
        elif dy<-tol:keys.append('up')
        for k in keys:drv.osk(k,.06 if len(keys)>1 else .085)
        if p==last:stuck+=1
        else:stuck=0
        last=p
        if stuck==8:
            log('stuck',p,'target',tx,ty)
            # one perpendicular nudge, never a big reversal
            if keys and keys[0] in ('up','down'):drv.osk('right',.08);drv.osk('left',.08)
            else:drv.osk('up',.08)
            stuck=0
    log('nav MAXIT',tx,ty,'pos',drv.pos());return False
def holdboth(keys,sec):
    for k in keys:_os_key(k,True)
    time.sleep(sec)
    for k in keys:_os_key(k,False)
    time.sleep(.08)
log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
# Descend from telescope dead-end, then scan east penetration along the horizontal corridor rows.
for target in [(490,150),(480,250),(470,292)]:
    ok=nav(*target,maxit=100,timeout=30)
    log('descent',target,'ok',ok,'pos',drv.pos())
for row in [292,300,282,310,270]:
    if drv.st().get('room_name')!='room_water6':break
    nav(430,row,maxit=100,timeout=26)
    a=drv.pos()
    cap=a
    for k in range(18):
        fleeif();holdboth(['right'],.18)
        p=drv.pos()
        if p[0] is not None:cap=p
        if drv.st().get('room_name')!='room_water6':break
    log('eastscan row',row,'start',a,'cap',cap,'room',drv.st().get('room_name'))
    if drv.st().get('room_name')!='room_water6':break
    st=drv.shot('runs/devin_swe1/w6_eastscan_r%d.png'%row)
    # Return slightly west for next row scan only if still inside; do not force exact backwards if room changed.
# If east opens far, keep following corridor and probe north openings at eastern x.
if drv.st().get('room_name')=='room_water6':
    p=drv.pos();log('pre-northpos',p)
    if p[0] and p[0]>500:
        for col in [520,540,560,580,600]:
            nav(col,292,maxit=90,timeout=24)
            a=drv.pos()
            for k in range(12):
                fleeif();holdboth(['up'],.18)
                q=drv.pos()
                if q[1] is not None:cap=q
            log('northscan col',col,'start',a,'cap',cap,'room',drv.st().get('room_name'))
            if drv.st().get('room_name')!='room_water6':break
st=drv.shot('runs/devin_swe1/w6_east_final.png')
log('FINAL',st.get('room_name'),drv.pos(),'hp',st.get('hp'),'kills',st.get('kills'),'plot',st.get('plot'),'objs',st.get('objs'))
