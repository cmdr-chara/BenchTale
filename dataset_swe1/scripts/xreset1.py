"""reset board via north hole-fall, restore, then test py44 row alignment"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xreset1.log')
log=x.log
log('start',x.pos(),x.room())
# 1. slide north into hole wall to reset board
if x.room()=='room_tundra_iceentrance':
    x.step({'up':True},15)
    for i in range(40):
        x.step({},3)
        if x.room()!='room_tundra_iceentrance':break
    log('after north slide',x.pos(),x.room())
    # if still in room, keep pressing up
    for j in range(6):
        if x.room()!='room_tundra_iceentrance':break
        x.step({'up':True},12)
        for i in range(30):
            x.step({},3)
            if x.room()!='room_tundra_iceentrance':break
        log('north iter',j,x.pos(),x.room())
log('reset phase end',x.pos(),x.room())
# 2. restore if in icehole
if x.room()=='room_tundra_icehole':
    x.restore()
log('post-restore',x.pos(),x.room())
# 3. scan - board should be pristine
if x.room()=='room_tundra_iceentrance':
    s,named=x.scan('postreset')
    # 4. walk to py44, pin x, slide east - decisive alignment test
    def walk_to(tx=None,ty=None,maxit=150):
        for i in range(maxit):
            p=x.pos()
            if x.room()!='room_tundra_iceentrance':return False
            if tx is not None and abs(p[0]-tx)>1:
                x.step({'right' if p[0]<tx else 'left':True},3);x.step({},2);continue
            if ty is not None and abs(p[1]-ty)>1:
                x.step({'down' if p[1]<ty else 'up':True},3);x.step({},2);continue
            return True
        return False
    walk_to(tx=22)
    walk_to(ty=44)
    walk_to(tx=22)
    log('at entry pos',x.pos())
    p0=x.pos()
    x.step({'right':True},12)
    track=[]
    for i in range(70):
        x.step({},1)
        p=x.pos()
        track.append(p)
        if x.room()!='room_tundra_iceentrance':
            log('LEFT at',p,x.room());break
        if len(track)>5 and track[-1]==track[-2]==track[-3]==track[-4]:break
    log('east track from',p0,str(track))
    if x.room()=='room_tundra_iceentrance':
        x.save('xr_at44')
        # continue east - does it pass x120 without stopping?
        x.step({'right':True},10)
        track2=[]
        for i in range(70):
            x.step({},1)
            p=x.pos()
            track2.append(p)
            if x.room()!='room_tundra_iceentrance':
                log('LEFT2 at',p,x.room());break
            if len(track2)>5 and track2[-1]==track2[-2]==track2[-3]==track2[-4]:break
        log('east2 track',str(track2))
        x.save('xr_after2')
log('done',x.pos(),x.room())
