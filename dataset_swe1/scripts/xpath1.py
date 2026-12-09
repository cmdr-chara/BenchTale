"""continue path1 from B(241,25): south to L, west to K, north to C, east D,E, south J, west I, north G, east H, north F, east exit"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xpath1.log')
log=x.log
log('start',x.pos(),x.room())
def slide(d,tag,hold=12):
    p0=x.pos()
    x.step({d:True},hold)
    end,st=x.settle()
    log(f'{tag}: {p0}->{end} [{st}]')
    if x.room()=='room_tundra_iceentrance':
        x.save('xp1_'+tag)
    return end,st
p=x.pos()
if not(230<=p[0]<=250 and 15<=p[1]<=40):
    log('NOT ON B - aborting, pos',p)
else:
    log('on B confirmed, executing path continuation')
    seq=[
     ('down','L'),
     ('left','K'),
     ('up','C'),
     ('right','D'),
     ('right','E'),
     ('down','J'),
     ('left','I'),
     ('up','G'),
     ('right','H'),
     ('up','F'),
    ]
    ok=True
    for d,tag in seq:
        end,st=slide(d,tag)
        if x.room()!='room_tundra_iceentrance':
            log('LEFT ROOM during',tag,'at',x.pos(),x.room())
            ok=False
            break
        if st!='rest':
            log('non-rest stop at',tag,st)
    if ok and x.room()=='room_tundra_iceentrance':
        log('PATH DONE - at F? pos',x.pos())
        x.save('xp1_atF')
        log('attempting east exit')
        x.step({'right':True},12)
        track=[]
        for i in range(90):
            x.step({},2)
            p=x.pos()
            track.append(p)
            if x.room()!='room_tundra_iceentrance':
                log('ROOM CHANGE at',p,x.room())
                break
            if len(track)>6 and track[-1]==track[-2]==track[-3]:
                log('exit stalled at',p)
                break
        log('exit track tail',track[-6:],'final',x.pos(),x.room())
        stt=x.stt()
        log('plot',stt.get('plot'),'hp',stt.get('hp'),'kills',stt.get('kills'))
        x.save('xp1_final')
log('done',round(time.time()-x.t0,1))
