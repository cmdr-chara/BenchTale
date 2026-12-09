import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav
from undertale_bench.ipc import _os_key
hotnav.attach()
def log(*a):print(*a,flush=True)
def settle(timeout=5):
    t0=time.time();last=None;stable=0
    while time.time()-t0<timeout:
        s=drv.st()
        if s.get('room')!=163:return True
        if s.get('dialogue') or s.get('choicer'):
            hotnav.tapz(.2);continue
        p=drv.pos()
        if not s.get('interact') and s.get('mv')==1:
            if p==last:stable+=1
            else:stable=0
            if stable>=3:return True
        last=p;time.sleep(.16)
    log('settle timeout',drv.pos(),{k:drv.st().get(k) for k in ('interact','mv','dialogue','room')})
    return False
def mv(k,sec=.55,label=''):
    p0=drv.pos()
    _os_key(k,True);time.sleep(sec);_os_key(k,False)
    settle()
    p=drv.pos();log(label or k,p0,'->',p,'room',drv.st().get('room'))
    return p
def near(p,x,y,tol=4):
    return p and p[0] is not None and abs(p[0]-x)<=tol and abs(p[1]-y)<=tol
log('start',drv.pos(),'room',drv.st().get('room'),'hp',drv.st().get('hp'))
# Current salvage: wrong-state W1 top. One rightward flight recreates the correct post-first-left state on M1.
p=mv('right',.55,'0-right-resynchronize')
if not near(p,420,145,6):
    log('RESYNC_MISMATCH expected (420,145); stopping before scrambling further');hotnav.shot('runs/devin_swe1/rpuzzle_finish_fail.png');sys.exit(2)
steps=[
 ('up',.55,'1-up',420,44),
 ('down',.55,'2-down',420,144),
 ('down',.55,'3-down',420,244),
 ('down',.55,'4-down',420,344),
 ('left',.55,'5-left',320,345),
 ('up',.55,'6-up',320,244),
 ('down',.55,'7-down',320,344),
 ('up',.55,'8-up',320,244),
 ('up',.55,'9-up',320,144),
]
for k,sec,lab,ex,ey in steps:
    p=mv(k,sec,lab)
    if drv.st().get('room')!=163:
        log('unexpected room change',drv.st().get('room'));break
    if not near(p,ex,ey,7):
        log('MISMATCH',lab,'expected',ex,ey,'got',p,'stopping')
        hotnav.shot('runs/devin_swe1/rpuzzle_finish_fail.png')
        sys.exit(3)
if drv.st().get('room')==163:
    # Correct final state: west is open/flying from W1 top. Keep walking west through doorA.
    for i in range(5):
        p=mv('left',.75,'final-west-%d'%i)
        if drv.st().get('room')!=163:break
    log('final',drv.pos(),'room',drv.st().get('room'),drv.st().get('room_name'),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'))
    hotnav.shot('runs/devin_swe1/rpuzzle_finish_end.png')
