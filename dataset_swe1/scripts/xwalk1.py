"""probe walk-across-pad mechanics: navigate to H, then careful short north walks with dense logging"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to
x=X('runs/devin_swe1/xwalk1.log')
log=x.log
log('start',x.pos(),x.room())
if x.room()=='room_tundra_icehole':
    x.restore()
def slide(d,tag,hold=12):
    p0=x.pos()
    x.step({d:True},hold)
    end,st=x.settle()
    log(f'{tag}: {p0}->{end} [{st}]')
    return end,st
# route to H: py44 lane, east x2 (C,D), south to G, east to H
walk_to(x,tx=22);walk_to(x,ty=44);walk_to(x,tx=22)
slide('right','c')
slide('right','d')
slide('down','g')
slide('right','h')
p=x.pos()
log('at H?',p)
if x.room()!='room_tundra_iceentrance':
    log('LOST - abort');raise SystemExit
x.save('xw_atH')
# careful north probe: 2-frame presses with logging, detect walk vs slide transition
log('--- north walk probe')
for i in range(20):
    p0=x.pos()
    x.step({'up':True},2)
    x.step({},2)
    p=x.pos()
    r=x.room()
    log(f'n{i}: {p0}->{p} {r}')
    if r!='room_tundra_iceentrance':
        log('LEFT ROOM');break
    if p[1]<70:
        log('reached y70 - stopping probe')
        break
    x.save(f'xw_n{i}')
log('done',x.pos(),x.room())
