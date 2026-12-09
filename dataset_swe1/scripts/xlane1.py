"""decisive: reset board, enter py26 lane, east chain with screenshots"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to,reset_board
x=X('runs/devin_swe1/xlane1.log')
log=x.log
log('start',x.pos(),x.room())
# if stuck mid-field or odd position, try to retreat west first
p=x.pos()
if x.room()=='room_tundra_iceentrance' and p[0]>50:
    for j in range(6):
        x.step({'left':True},10)
        end,st=x.settle()
        log('preretreat',end,st)
        if x.pos()[0]<50 or x.room()!='room_tundra_iceentrance':break
reset_board(x)
x.save('xl_pristine')
# decisive py26 entry
walk_to(x,tx=22);walk_to(x,ty=26);walk_to(x,tx=22)
log('entry pos',x.pos())
for sl in range(4):
    x.step({'right':True},12)
    end,st=x.settle()
    log(f'py26 slide{sl+1} end',end,st)
    if x.room()!='room_tundra_iceentrance':break
    x.save(f'xl_s{sl+1}')
    if end[0]>=240:break
log('done',x.pos(),x.room())
