import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to
x=X('runs/devin_swe1/xfnorth.log')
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
    # walk north with 6-frame presses - how far can we go?
    for i in range(14):
        x.step({'up':True},6)
        x.step({},2)
        pp=x.pos()
        log('nw',i,pp,x.room())
        if x.room()!='room_tundra_iceentrance':break
        if pp[1]<62:break
    x.save('xfn_north')
    # now try east slide from wherever we are
    if x.room()=='room_tundra_iceentrance':
        p0=x.pos()
        x.step({'right':True},10)
        track=[]
        for i in range(60):
            x.step({},1)
            pp=x.pos()
            track.append(pp)
            if x.room()!='room_tundra_iceentrance':
                log('LEFT at',pp,x.room());break
            if len(track)>5 and track[-1]==track[-2]==track[-3]==track[-4]:break
        log('east track from',p0,track[-6:])
log('done',x.pos(),x.room())
