import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a): print(*a,flush=True)
def fleeif():
    if drv.ib():
        log('battle start hp',drv.st().get('hp'))
        drv.flee()
        log('battle end hp',drv.st().get('hp'),'pos',drv.pos())
def nav(tx,ty,maxit=90,tol=3,timeout=30):
    t0=time.time();last=None;stuck=0
    for i in range(maxit):
        if time.time()-t0>timeout:log('nav TIMEOUT',tx,ty,'pos',drv.pos());return False
        fleeif();p=drv.pos()
        if p[0] is None:time.sleep(0.15);continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        keys=[]
        if dx>tol:keys.append('right')
        elif dx<-tol:keys.append('left')
        if dy>tol:keys.append('down')
        elif dy<-tol:keys.append('up')
        for k in keys:drv.osk(k,0.065 if len(keys)>1 else 0.09)
        if p==last:stuck+=1
        else:stuck=0
        last=p
        if stuck==8:
            log('stuck',p,'target',tx,ty)
            # perpendicular nudges without backtracking far
            if keys and keys[0] in ('up','down'):
                drv.osk('right',0.08);drv.osk('left',0.08)
            else:
                drv.osk('up',0.08)
            stuck=0
    log('nav MAXIT',tx,ty,'pos',drv.pos());return False
log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
# enter vertical shaft visible at east end and probe north.
for target in [(458,292),(458,260),(458,230),(458,200),(458,170),(458,140),(458,110),(470,90),(488,78)]:
    if drv.st().get('room_name')!='room_water6':break
    ok=nav(*target,maxit=90,timeout=28)
    log('target',target,'ok',ok,'pos',drv.pos(),'room',drv.st().get('room_name'))
st=drv.shot('runs/devin_swe1/w6_north_probe.png')
log('shot',st.get('room_name'),drv.pos(),'hp',st.get('hp'),'plot',st.get('plot'))
# bounded east then north door pushes
for i in range(12):
    if drv.st().get('room_name')!='room_water6':break
    before=(drv.st().get('room_name'),drv.pos())
    drv.osk('right',0.20);time.sleep(0.07);drv.osk('up',0.20);time.sleep(0.08)
    log('doorpush',i,before,'->',drv.st().get('room_name'),drv.pos())
log('FINAL',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'),'plot',drv.st().get('plot'),'objs',drv.st().get('objs'))
