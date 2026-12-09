import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xeast2.log')
log=x.log
log('start',x.pos(),x.room())
lastroom=x.room()
for j in range(60):
    p0=x.pos()
    x.step({'right':True},10)
    x.step({},2)
    p=x.pos()
    r=x.room()
    if r!=lastroom:
        log('ROOM CHANGE',lastroom,'->',r,'at',p)
        lastroom=r
        x.save('xe_roomchange')
        if j>0:break
    if j%10==0:log('at',p,r)
    # stop if stuck
    if p==p0:
        x.step({'right':True},10)
        x.step({},2)
        if x.pos()==p:
            log('stuck at',p,r);break
stt=x.stt()
log('final',x.pos(),x.room(),'plot',stt.get('plot'),'hp',stt.get('hp'))
x.save('xe2_final')
