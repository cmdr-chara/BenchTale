import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a):print(*a,flush=True)
def fleeif():
    if drv.ib():
        log('battle flee hp',drv.st().get('hp'));drv.flee();log('battle done',drv.pos(),'hp',drv.st().get('hp'))
def nav(tx,ty,maxit=90,tol=3,timeout=25):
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
        for k in keys:drv.osk(k,.05 if len(keys)>1 else .075)
    return False
def facez(face,name):
    s0=drv.st()
    drv.osk(face,.06);time.sleep(.12)
    drv.tap('z',.12);time.sleep(.9)
    st=drv.shot('runs/devin_swe1/'+name)
    log('facez',face,name,'pos',drv.pos(),'dialogue',st.get('dialogue'),'interact',st.get('interact'),'msgtail',str(st.get('msg'))[-80:])
    return st
log('START',drv.st().get('room_name'),drv.pos())
fleeif()
# z-test the waterfall itself from the dead-end.
nav(500,90,tol=3,timeout=25)
facez('up','w6_zfall.png')
# clear any dialogue
for _ in range(6):
    if not drv.st().get('dialogue'):break
    drv.tap('z',.12);time.sleep(.45)
# east echo flower: object physically blocks rows 268-289 around x620-650; probe facings.
nav(620,280,tol=3,timeout=40)
for face in ['right','up','down','left']:
    st=facez(face,'w6_zecho_'+face+'.png')
    if st.get('dialogue') or st.get('interact'):
        log('ECHO candidate',face)
        break
# leave dialogue after capturing it; do not mash excessively if closed already
for _ in range(8):
    if not drv.st().get('dialogue'):break
    drv.tap('z',.12);time.sleep(.45)
log('FINAL',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'),'plot',drv.st().get('plot'))
