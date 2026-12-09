"""scan entry py values - measure east slide stop positions per row alignment"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xpyscan.log')
log=x.log
log('start',x.pos(),x.room())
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
def retreat_west():
    for j in range(8):
        p=x.pos()
        if x.room()!='room_tundra_iceentrance':return
        if p[0]<50:return
        x.step({'left':True},10)
        end,st=x.settle()
        log('  retreat w:',p,'->',end,st)
def test_py(py):
    walk_to(tx=22)
    walk_to(ty=py)
    walk_to(tx=22)
    p0=x.pos()
    log(f'--- py{py} entry at',p0)
    if x.room()!='room_tundra_iceentrance':return
    x.step({'right':True},12)
    end,st=x.settle()
    log(f'py{py} slide1: {p0}->{end} [{st}]')
    if x.room()=='room_tundra_iceentrance' and end[0]<230:
        x.step({'right':True},10)
        end2,st2=x.settle()
        log(f'py{py} slide2: {end}->{end2} [{st2}]')
        if x.room()=='room_tundra_iceentrance' and end2[0]<230:
            x.step({'right':True},10)
            end3,st3=x.settle()
            log(f'py{py} slide3: {end2}->{end3} [{st3}]')
    retreat_west()
for py in [40,46,52,58]:
    if x.room()!='room_tundra_iceentrance':break
    test_py(py)
x.save('xpy_end')
log('done',x.pos(),x.room())
