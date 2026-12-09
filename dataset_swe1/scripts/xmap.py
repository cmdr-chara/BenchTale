"""map the west snow strip walkable geometry - careful walking only, no sliding"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xmap.log')
log=x.log
log('start',x.pos(),x.room())
if x.room()=='room_tundra_icehole':
    x.restore()
log('post-restore',x.pos(),x.room())
# climb-out positions vary. First: how does restore position work - save screenshot
x.save('xm_restore')
# test 1: walk east on snow from current position - how far before ice (watch for x stall = wall, or slide = ice entry)
def probe_east(maxsteps=30):
    p0=x.pos()
    track=[]
    for i in range(maxsteps):
        x.step({'right':True},2)
        x.step({},1)
        p=x.pos()
        track.append(p)
        if x.room()!='room_tundra_iceentrance':
            return track,'left'
        # ice entry detection: x jumps fast (sliding covers 3px/frame same as walk actually) - look for continued movement after release
    return track,'ok'
# measure: at current row, tap east and see if sliding continues after release
log('probe east from',x.pos())
tr,res=probe_east()
log('east track',tr[:12],res)
# settle check - is the player sliding or at rest
end,st=x.settle()
log('settled',end,st,x.room())
x.save('xm_east1')
# scan to see if any flip happened
if x.room()=='room_tundra_iceentrance':
    s,named=x.scan('post-east')
log('done',x.pos(),x.room())
