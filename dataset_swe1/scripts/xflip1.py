"""flip semantics: fresh board, one stop at x82, retreat, scan"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xflip1.log')
log=x.log
log('start',x.pos(),x.room())
if x.room()=='room_tundra_icehole':
    x.restore()
log('post-restore',x.pos(),x.room())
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
# scan pristine baseline
x.scan('baseline')
# enter py44, one slide east
walk_to(tx=22);walk_to(ty=44);walk_to(tx=22)
x.step({'right':True},12)
end,st=x.settle()
log('slide1 end',end,st)
# retreat west to snow
x.step({'left':True},10)
end2,st2=x.settle()
log('retreat end',end2,st2)
# scan from snow - which tiles red?
x.scan('afterone')
x.save('xf_afterone')
log('done',x.pos(),x.room())
