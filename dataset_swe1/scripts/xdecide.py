"""decisive: player should be at (52,175) on ice edge - press east and track"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xdecide.log')
log=x.log
log('start',x.pos(),x.room())
# press east with long hold and dense tracking
p0=x.pos()
x.step({'right':True},15)
track=[]
for i in range(70):
    x.step({},1)
    p=x.pos()
    track.append(p)
    if x.room()!='room_tundra_iceentrance':
        log('LEFT at',p,x.room());break
    if len(track)>5 and track[-1]==track[-2]==track[-3]==track[-4]:
        break
log('east track from',p0)
log(str(track))
if x.room()=='room_tundra_iceentrance':
    s,named=x.scan('post')
    x.save('xd_post')
log('done',x.pos(),x.room())
