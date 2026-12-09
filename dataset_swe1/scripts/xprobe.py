"""decisive row alignment probe: restore, walk to py176, slide east with dense tracking"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xprobe.log')
log=x.log
log('start',x.pos(),x.room())
if x.room()=='room_tundra_icehole':
    x.restore()
log('post-restore',x.pos(),x.room())
if x.room()!='room_tundra_iceentrance':
    log('WRONG ROOM abort');sys.exit()
s,named=x.scan('baseline')
# walk south carefully to py176 - small steps with room checks
for i in range(40):
    p=x.pos()
    if x.room()!='room_tundra_iceentrance':
        log('LEFT at',p);break
    if p[1]>=176:break
    keys={'down':True}
    if p[0]>24:keys['left']=True
    x.step(keys,1)
    x.step({},1)
log('at row',x.pos(),x.room())
x.save('xp_atrow')
# dense east slide: press east in small bursts, track every position
track=[]
p0=x.pos()
x.step({'right':True},12)
for i in range(60):
    x.step({},1)
    p=x.pos()
    track.append(p)
    if x.room()!='room_tundra_iceentrance':
        log('LEFT at',p,x.room());break
    if len(track)>5 and track[-1]==track[-2]==track[-3]==track[-4]:
        log('rested at',p);break
log('east track from',p0)
log(str(track))
s,named=x.scan('post')
x.save('xp_post')
log('done',x.pos(),x.room())
