import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to
x=X('runs/devin_swe1/xacvert.log')
log=x.log
if x.room()=='room_tundra_icehole':
    x.restore()
def slide(d,tag,hold=12):
    p0=x.pos()
    x.step({d:True},hold)
    end,st=x.settle()
    log('%s: %s->%s [%s]'%(tag,p0,end,st))
    return end,st
log('start',x.pos(),x.room())
# enter py26 lane -> A, then slide south down x80 - stops at C or passes?
walk_to(x,tx=22);walk_to(x,ty=26);walk_to(x,tx=22)
slide('right','toA')
slide('down','A_south')
p=x.pos()
log('post A_south',p,x.room())
if x.room()=='room_tundra_iceentrance':
    slide('up','back_north')
    log('post north',x.pos(),x.room())
    # if at C, also test south continues to K?
    if x.room()=='room_tundra_iceentrance':
        slide('down','south2')
        log('post south2',x.pos(),x.room())
log('done',x.pos(),x.room())
