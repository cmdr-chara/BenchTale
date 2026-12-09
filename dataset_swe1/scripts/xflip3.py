"""decisive lane test: enter py26 (hitbox should be in row y40 if offset theory right)
slide east chain, measure stops, screenshot after each"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xflip3.log')
log=x.log
log('start',x.pos(),x.room())
if x.room()=='room_tundra_icehole':
    x.restore()
def walk_to(tx=None,ty=None,maxit=150):
    for i in range(maxit):
        p=x.pos()
        if x.room()!='room_tundra_iceentrance':return False
        if tx is not None and abs(p[0]-tx)>1:
            x.step({'right' if p[0]<tx else 'left':True},3);x.step({},2);continue
        if ty is not None and abs(p[1]-ty)>1:
            x.step({'down' if p[1]<ty else 'up':True},3);x.step({},2);continue
        return True
    return False
# reset board first if needed: hole-fall then restore - conservative: always reset
log('resetting board')
walk_to(tx=22);walk_to(ty=44);walk_to(tx=22)
x.step({'right':True},12);x.settle()
x.step({'up':True},12)
for i in range(40):
    x.step({},3)
    if x.room()!='room_tundra_iceentrance':break
if x.room()=='room_tundra_icehole':
    x.restore()
log('post reset',x.pos(),x.room())
# decisive: enter py26
walk_to(tx=22);walk_to(ty=26);walk_to(tx=22)
log('entry pos',x.pos())
for sl in range(4):
    x.step({'right':True},12)
    end,st=x.settle()
    log(f'py26 slide{sl+1} end',end,st)
    if x.room()!='room_tundra_iceentrance':break
    x.save(f'xf3_s{sl+1}')
    if st=='rest' and end[0]<50:break
    if end[0]>240:break
log('done',x.pos(),x.room())
