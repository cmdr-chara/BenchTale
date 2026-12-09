"""flip identity vs py: reset, enter py40, one slide, retreat, screenshot; then py52"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xflip2.log')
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
def reset_board():
    """slide north into holes - only works if mid-field or on snow? just walk north on snow then slide in"""
    # enter at py44 and slide north mid-field: simpler - walk to snow north edge and slide east then north
    pass
def one_test(py,tag):
    walk_to(tx=22);walk_to(ty=py);walk_to(tx=22)
    x.step({'right':True},12)
    end,st=x.settle()
    log(f'{tag} slide1 end',end,st)
    x.step({'left':True},10)
    end2,st2=x.settle()
    log(f'{tag} retreat end',end2,st2)
    x.save('xf2_'+tag)
    log(f'{tag} screenshot saved pos',x.pos())
# board currently: C flipped from last test. Test py40 first - but need pristine baseline per test.
# actually flip identity readable regardless: screenshot shows which NEW tile red vs before.
# simpler: reset board by hole-fall between tests. currently on snow x40 - walk north to py30 and slide east then up? 
# easiest reset: fall in hole via north: slide east at py44 to x82, then press up - column x80 north of y40 = holes
log('--- resetting board via x80-north hole')
walk_to(tx=22);walk_to(ty=44);walk_to(tx=22)
x.step({'right':True},12)
x.settle()
x.step({'up':True},12)
for i in range(40):
    x.step({},3)
    if x.room()!='room_tundra_iceentrance':break
log('after reset attempt',x.pos(),x.room())
if x.room()=='room_tundra_icehole':
    x.restore()
log('post restore',x.pos(),x.room())
one_test(40,'py40')
log('done',x.pos(),x.room())
