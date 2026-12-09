"""measure x120/x160 vertical lane behavior:
enter py44 lane -> east to D(x121) -> south test (G?) -> east test (H?) -> north test (F?)"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to
x=X('runs/devin_swe1/xvert1.log')
log=x.log
log('start',x.pos(),x.room())
if x.room()=='room_tundra_icehole':
    x.restore()
log('post-restore',x.pos(),x.room())
def slide(d,tag,hold=12):
    p0=x.pos()
    x.step({d:True},hold)
    end,st=x.settle()
    log(f'{tag}: {p0}->{end} [{st}]')
    if x.room()=='room_tundra_iceentrance':x.save('xv_'+tag)
    return end,st
# get to D: enter py44, east east
walk_to(x,tx=22);walk_to(x,ty=44);walk_to(x,tx=22)
slide('right','toC')
slide('right','toD')
# south from D - stops at G?
slide('down','Dsouth')
# whatever happened - probe east/west/north from there
p=x.pos()
log('post-Dsouth pos',p)
if x.room()=='room_tundra_iceentrance':
    slide('right','probeE')
    slide('up','probeN')
    slide('down','probeS')
    slide('left','probeW')
log('done',x.pos(),x.room())
