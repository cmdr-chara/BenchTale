"""PATH1 EXECUTION from tile A - player should be standing on A(82,49) red now.
Path: A->B->L->K->C->D->E->J->I->G->H->F then east exit y100."""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xexecute.log')
log=x.log
log('start',x.pos(),x.room())
def slide(d,tag,exr=None,eyr=None,hold=10):
    p0=x.pos()
    for att in range(3):
        x.step({d:True},hold)
        end,st=x.settle()
        if end!=p0:break
        log(f'  repress {d}')
    log(f'slide {tag}: {p0}->{end} [{st}]')
    ok=x.room()=='room_tundra_iceentrance'
    if exr and not(exr[0]<=end[0]<=exr[1]):ok=False
    if eyr and not(eyr[0]<=end[1]<=eyr[1]):ok=False
    x.save('xe_'+tag)
    return end,ok
# verify still on A
p=x.pos()
if not(75<=p[0]<=95 and 40<=p[1]<=65):
    log('NOT ON A - aborting, pos',p)
else:
    log('on A confirmed, executing path')
    moves=[
     ('right','B',(225,260),None),
     ('down','L',(225,260),(175,200)),
     ('left','K',(65,100),None),
     ('up','C',(65,100),(60,90)),
     ('right','D',(105,140),None),
     ('right','E',(185,220),None),
     ('down','J',(185,220),(140,170)),
     ('left','I',(105,140),None),
     ('up','G',(105,140),(110,140)),
     ('right','H',(145,180),None),
     ('up','F',(145,180),(95,125)),
    ]
    success=True
    for d,tag,exr,eyr in moves:
        end,ok=slide(d,tag,exr,eyr)
        log(f'  {tag}: ok={ok} end={end}')
        if not ok:
            log('ABORT at',tag)
            success=False
            break
    if success:
        log('ALL MOVES DONE - scanning board state')
        s,named=x.scan('complete')
        x.save('xe_complete')
        log('attempting east exit from F')
        p0=x.pos()
        x.step({'right':True},12)
        track=[]
        for i in range(80):
            x.step({},2)
            p=x.pos()
            track.append(p)
            if x.room()!='room_tundra_iceentrance':
                log('ROOM CHANGE at',p,x.room())
                break
        log('exit track',track[-8:],'final',x.pos(),x.room())
        log('plot',x.stt().get('plot'),'hp',x.stt().get('hp'))
        x.save('xe_final')
log('done',round(time.time()-x.t0,1))
