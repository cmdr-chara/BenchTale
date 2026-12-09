import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to
x=X('runs/devin_swe1/xhsouth.log')
log=x.log
log('start',x.pos(),x.room())
if x.room()=='room_tundra_icehole':
    x.restore()
def slide(d,tag,hold=12):
    p0=x.pos()
    x.step({d:True},hold)
    end,st=x.settle()
    log('%s: %s->%s [%s]'%(tag,p0,end,st))
    return end,st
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
    # probe south from H with dense tracking
    p0=x.pos()
    x.step({'down':True},12)
    track=[]
    for i in range(60):
        x.step({},1)
        pp=x.pos()
        track.append(pp)
        if x.room()!='room_tundra_iceentrance':
            log('LEFT at',pp,x.room());break
        if len(track)>5 and track[-1]==track[-2]==track[-3]==track[-4]:break
    log('H_south track',track)
    log('end',x.pos(),x.room())
    # if still in room, try walking experiments: can we walk east-west on H pad?
    if x.room()=='room_tundra_iceentrance':
        x.save('xh_postsouth')
log('done',x.pos(),x.room())
