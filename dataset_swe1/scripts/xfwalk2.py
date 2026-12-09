import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to
x=X('runs/devin_swe1/xfwalk2.log')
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
walk_to(x,tx=22);walk_to(x,ty=44);walk_to(x,tx=22)
slide('right','c')
slide('right','d')
slide('down','g')
slide('right','h')
p=x.pos()
if x.room()!='room_tundra_iceentrance' or abs(p[0]-160)>6:
    log('not at H abort',p)
else:
    # walk north only 2 presses (12+12 frames) -> should be ~py79
    for i in range(2):
        x.step({'up':True},6)
        x.step({},3)
    p=x.pos()
    log('walked to',p)
    x.save('xfw_atF')
    # scan whether F flipped - player occludes but try later from snow
    # east probe
    x.step({'right':True},10)
    track=[]
    for i in range(70):
        x.step({},1)
        pp=x.pos()
        track.append(pp)
        if x.room()!='room_tundra_iceentrance':
            log('LEFT at',pp,x.room());break
        if len(track)>5 and track[-1]==track[-2]==track[-3]==track[-4]:break
    log('east track tail',track[-8:])
    log('final',x.pos(),x.room())
log('done',x.pos(),x.room())
