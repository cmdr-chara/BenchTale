"""from current position - walk to py50, commit east, dense track"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xn2.log')
log=x.log
log('start',x.pos(),x.room())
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
walk_to(ty=50)
log('at row',x.pos())
x.save('xn2_atrow')
p0=x.pos()
x.step({'right':True},15)
track=[]
for i in range(70):
    x.step({},1)
    p=x.pos()
    track.append(p)
    if x.room()!='room_tundra_iceentrance':
        log('LEFT at',p,x.room());break
    if len(track)>5 and track[-1]==track[-2]==track[-3]==track[-4]:
        break
log('east track from',p0,str(track))
if x.room()=='room_tundra_iceentrance':
    s,named=x.scan('post')
    x.save('xn2_post')
log('done',x.pos(),x.room())
