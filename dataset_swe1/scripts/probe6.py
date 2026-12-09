import sys,time,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from PIL import Image
import numpy as np
drv.attach()
def log(*a): print(*a,flush=True)
def fleeif():
    if drv.ib():
        log('battle fled start hp',drv.st().get('hp'))
        drv.flee()
        log('battle end',drv.st().get('room_name'),'hp',drv.st().get('hp'),'pos',drv.pos())
def nav(tx,ty,maxit=90,tol=3,timeout=35):
    t0=time.time();last=None;stuck=0
    for i in range(maxit):
        if time.time()-t0>timeout:
            log('nav TIMEOUT',tx,ty,'pos',drv.pos());return False
        fleeif()
        p=drv.pos()
        if p[0] is None: time.sleep(0.15); continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        keys=[]
        if dx>tol:keys.append('right')
        elif dx<-tol:keys.append('left')
        if dy>tol:keys.append('down')
        elif dy<-tol:keys.append('up')
        for k in keys:
            drv.osk(k,0.07 if len(keys)>1 else 0.10)
        if p==last: stuck+=1
        else: stuck=0
        last=p
        if stuck==8:
            log('nav stuck at',p,'target',tx,ty)
            # perpendicular wiggle, then keep trying bounded
            if keys and keys[0] in ('left','right'):
                drv.osk('down',0.12);drv.osk('up',0.12)
            elif keys:
                drv.osk('right',0.12);drv.osk('left',0.12)
            stuck=0
    log('nav MAXIT',tx,ty,'pos',drv.pos());return False
def shot(name):
    st=drv.shot('runs/devin_swe1/'+name)
    log('shot',name,'state',st.get('room_name'),drv.pos(),'hp',st.get('hp'),'plot',st.get('plot'))
log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'),'plot',drv.st().get('plot'),'objs',drv.st().get('objs'))
shot('w6_start.png')
# Try the obvious perimeter route: east along entry corridor, then north near far east.
for target in [(180,331),(300,331),(430,331),(450,300),(450,240),(450,180),(450,120),(470,90),(490,78)]:
    ok=nav(*target,maxit=80,timeout=30)
    log('target',target,'ok',ok,'pos',drv.pos(),'room',drv.st().get('room_name'))
    if drv.st().get('room_name')!='room_water6':break
shot('w6_probe_end.png')
# Push east/north into any nearby door zone in bounded pulses.
for i in range(14):
    if drv.st().get('room_name')!='room_water6':break
    before=(drv.st().get('room_name'),drv.pos())
    drv.osk('right',0.25); time.sleep(0.08); drv.osk('up',0.22); time.sleep(0.1)
    log('doorpush',i,before,'->',drv.st().get('room_name'),drv.pos())
log('FINAL',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'),'plot',drv.st().get('plot'),'objs',drv.st().get('objs'))
