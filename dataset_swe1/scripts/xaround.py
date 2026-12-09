import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xaround.log')
log=x.log
log('start',x.pos(),x.room())
x.save('xa_start')
# go down first, then east
for j in range(8):
    x.step({'down':True},10)
    x.step({},2)
log('after down',x.pos())
x.save('xa_down')
lastroom=x.room()
for j in range(50):
    p0=x.pos()
    x.step({'right':True},12)
    x.step({},2)
    p=x.pos()
    r=x.room()
    if r!=lastroom:
        log('ROOM CHANGE',lastroom,'->',r,'at',p)
        lastroom=r
        x.save('xa_newroom')
        break
    if p==p0:
        x.step({'down':True},6)
        x.step({},2)
        log('shift at',p)
    if j%8==0:log('at',p,r)
stt=x.stt()
log('final',x.pos(),x.room(),'plot',stt.get('plot'))
x.save('xa_final')
