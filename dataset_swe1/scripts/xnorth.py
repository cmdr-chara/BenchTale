"""north approach probe: walk north on snow, test east entry at rows"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xnorth.log')
log=x.log
log('start',x.pos(),x.room())
if x.room()=='room_tundra_icehole':
    x.restore()
log('post-restore',x.pos(),x.room())
def walk_to(tx=None,ty=None,maxit=120):
    for i in range(maxit):
        p=x.pos()
        if x.room()!='room_tundra_iceentrance':return False
        if tx is not None and abs(p[0]-tx)>1:
            x.step({'right' if p[0]<tx else 'left':True},3)
            x.step({},2)
            continue
        if ty is not None and abs(p[1]-ty)>1:
            x.step({'down' if p[1]<ty else 'up':True},3)
            x.step({},2)
            continue
        return True
    return False
# pin x then walk north as far as possible - test limit
walk_to(tx=22)
log('x pinned',x.pos())
# walk north in small steps, log each
track=[]
for i in range(60):
    p=x.pos()
    if x.room()!='room_tundra_iceentrance':
        log('LEFT at',p,x.room());break
    x.step({'up':True},3)
    x.step({},2)
    p2=x.pos()
    track.append(p2)
    if len(track)>3 and track[-1]==track[-2]==track[-3]:
        log('north stuck at',p2);break
log('north track',track)
x.save('xn_north')
log('done',x.pos(),x.room())
