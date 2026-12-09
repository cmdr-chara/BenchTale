import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to
x=X('runs/devin_swe1/xhexit.log')
log=x.log
log('start',x.pos(),x.room())
def slide(d,tag,hold=12):
    p0=x.pos()
    x.step({d:True},hold)
    end,st=x.settle()
    log('%s: %s->%s [%s]'%(tag,p0,end,st))
    return end,st
p=x.pos()
if x.room()=='room_tundra_iceentrance' and p[0]>260:
    for j in range(6):
        x.step({'left':True},10)
        end,st=x.settle()
        log('retreat',end,st)
        if x.pos()[0]<50 or x.room()!='room_tundra_iceentrance':break
log('pre',x.pos(),x.room())
walk_to(x,tx=22);walk_to(x,ty=44);walk_to(x,tx=22)
slide('right','c')
slide('right','d')
slide('down','g')
slide('right','h')
p=x.pos()
log('at H?',p)
if x.room()!='room_tundra_iceentrance' or abs(p[0]-160)>6:
    log('not at H abort')
else:
    slide('right','H_east')
    log('post-east',x.pos(),x.room())
    if x.room()=='room_tundra_iceentrance':
        p=x.pos()
        if abs(p[0]-160)>6:
            slide('left','backH')
        slide('down','H_south')
        log('post-south',x.pos(),x.room())
log('done',x.pos(),x.room())
