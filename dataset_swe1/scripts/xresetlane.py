"""shared reset helper + decisive lane measurement.
reset: enter py44 lane, slide east x2 to x121, press up = x120-column north holes (confirmed working)"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X

def walk_to(x,tx=None,ty=None,maxit=150):
    for i in range(maxit):
        p=x.pos()
        if x.room()!='room_tundra_iceentrance':return False
        if tx is not None and abs(p[0]-tx)>1:
            x.step({'right' if p[0]<tx else 'left':True},3);x.step({},2);continue
        if ty is not None and abs(p[1]-ty)>1:
            x.step({'down' if p[1]<ty else 'up':True},3);x.step({},2);continue
        return True
    return False

def reset_board(x):
    log=x.log
    if x.room()=='room_tundra_icehole':
        x.restore()
    if x.room()!='room_tundra_iceentrance':return
    # get to x120 column on the y40-60 lane then slide north into holes
    walk_to(x,tx=22);walk_to(x,ty=44);walk_to(x,tx=22)
    for i in range(3):
        p=x.pos()
        if p[0]>=118:break
        x.step({'right':True},12)
        end,st=x.settle()
        log('reset eastslide',end,st)
        if x.room()!='room_tundra_iceentrance':break
    if x.room()!='room_tundra_iceentrance':
        if x.room()=='room_tundra_icehole':x.restore()
        return
    # now near x118-121 - press up into north holes
    for j in range(4):
        x.step({'up':True},12)
        for i in range(30):
            x.step({},3)
            if x.room()!='room_tundra_iceentrance':break
        if x.room()!='room_tundra_iceentrance':break
        log('reset north iter',j,x.pos())
    log('reset end',x.pos(),x.room())
    if x.room()=='room_tundra_icehole':
        x.restore()
    log('post-reset pos',x.pos(),x.room())
