"""WINNING EXECUTOR - full path: py26 A B L K C, retreat, py123 I J E D G H, walkN, east exit"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
from xresetlane import walk_to,reset_board
x=X('runs/devin_swe1/xwin.log')
log=x.log
def slide(d,tag,hold=12):
    p0=x.pos()
    x.step({d:True},hold)
    end,st=x.settle()
    log('%s: %s->%s [%s]'%(tag,p0,end,st))
    return end,st
log('start',x.pos(),x.room())
reset_board(x)
log('post-reset',x.pos(),x.room())
ok=True
def need(tag,end,xr,yr):
    global ok
    if x.room()!='room_tundra_iceentrance':
        log('LEFT ROOM at',tag);ok=False;return
    if not(xr[0]<=end[0]<=xr[1] and yr[0]<=end[1]<=yr[1]):
        log('MISALIGN at',tag,end,'expected x',xr,'y',yr);ok=False
# phase1: enter py26
walk_to(x,tx=22);walk_to(x,ty=26);walk_to(x,tx=22)
e,st=slide('right','A');need('A',e,(75,95),(20,35))
if ok:e,st=slide('right','B');need('B',e,(235,250),(20,35))
if ok:e,st=slide('down','L');need('L',e,(235,250),(155,170))
if ok:e,st=slide('left','K');need('K',e,(72,90),(155,170))
if ok:e,st=slide('up','C');need('C',e,(72,90),(40,55))
# retreat west to snow
if ok:
    e,st=slide('left','retreat');need('retreat',e,(30,55),(40,55))
    log('retreated to snow',x.pos())
# phase2: enter py123 lane
if ok:
    walk_to(x,ty=123)
    walk_to(x,tx=22)
    log('lane entry pos',x.pos())
    e,st=slide('right','I');need('I',e,(110,130),(115,130))
if ok:e,st=slide('right','J');need('J',e,(195,210),(115,130))
if ok:e,st=slide('up','E');need('E',e,(195,210),(40,55))
if ok:e,st=slide('left','D');need('D',e,(115,130),(40,55))
if ok:e,st=slide('down','G');need('G',e,(115,130),(95,112))
if ok:e,st=slide('right','H');need('H',e,(152,168),(95,112))
if ok:
    log('ALL 11 FLIPPED - walking north onto F')
    for i in range(12):
        p=x.pos()
        if p[1]<=79:break
        x.step({'up':True},2)
        x.step({},3)
    p=x.pos()
    log('walked to',p)
    x.save('xw_atF')
    log('final east exit')
    x.step({'right':True},10)
    track=[]
    for i in range(80):
        x.step({},2)
        pp=x.pos()
        track.append(pp)
        if x.room()!='room_tundra_iceentrance':
            log('ROOM CHANGE at',pp,x.room())
            break
        if len(track)>6 and track[-1]==track[-2]==track[-3]:
            break
    log('exit track tail',track[-6:])
    stt=x.stt()
    log('final',x.pos(),x.room(),'plot',stt.get('plot'),'hp',stt.get('hp'),'kills',stt.get('kills'))
    x.save('xw_final')
log('done ok',ok,x.pos(),x.room())
