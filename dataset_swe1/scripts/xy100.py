"""test lane y100 entry from west snow at py83 - does east slide stop at F?"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to,reset_board
x=X('runs/devin_swe1/xy100.log')
log=x.log
log('start',x.pos(),x.room())
reset_board(x)
log('post-reset',x.pos(),x.room())
# enter py83 lane - hitbox should be rows y100-120ish
walk_to(x,tx=22);walk_to(x,ty=83);walk_to(x,tx=22)
log('entry pos',x.pos())
for sl in range(3):
    x.step({'right':True},12)
    end,st=x.settle()
    log(f'py83 slide{sl+1} end',end,st)
    if x.room()!='room_tundra_iceentrance':break
    x.save(f'xy1_s{sl+1}')
    if end[0]>240:break
log('done',x.pos(),x.room())
