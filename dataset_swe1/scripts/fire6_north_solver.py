import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from undertale_bench.ipc import _os_key,_focus_game
KEYS=['left','right','up','down']

def log(*a):print(*a,flush=True)
def setkeys(want):
    want=set(want)
    for k in KEYS:_os_key(k,k in want)
def release():setkeys([])
def tapz(wait=.35):
    release();_os_key('z',True);time.sleep(.08);_os_key('z',False);time.sleep(wait)
def advance_text(maxn=4):
    for _ in range(maxn):
        s=drv.st()
        if not (s.get('dialogue') or s.get('choicer')):return
        tapz(.55)
def wait_control(maxt=3.5,tag='fly'):
    release();t0=time.time();last=None
    while time.time()-t0<maxt:
        s=drv.st();p=drv.pos()
        if p!=last:log(tag,p,'mv',s.get('mv'),'in',s.get('interact'));last=p
        if s.get('room_name')!='room_fire6':return ('room',s.get('room_name'),p)
        if s.get('in_battle'):return ('battle',s.get('room_name'),p)
        if time.time()-t0>.45 and s.get('mv')==1 and not s.get('interact'):
            return ('ok',s.get('room_name'),p)
        time.sleep(.035)
    return ('timeout',drv.st().get('room_name'),drv.pos())
def handle_interrupts():
    s=drv.st()
    if s.get('in_battle') or s.get('room_name')=='room_battle':
        release();log('battle hp',s.get('hp'),'bg',s.get('battlegroup'))
        ok=rlib.flee2()
        log('flee done',ok,'hp',drv.st().get('hp'),'pos',drv.pos())
        return True
    if s.get('dialogue') or s.get('choicer'):
        release();tapz(.55);return True
    return False
def osnav(tx,ty,tol=2.5,timeout=10,tag=''):
    t0=time.time();cur=None;last=None;stall=0;jig=0
    while time.time()-t0<timeout:
        s=drv.st();rm=s.get('room_name')
        if rm!='room_fire6':release();return ('room',rm,drv.pos())
        if handle_interrupts():time.sleep(.05);continue
        if s.get('interact') or s.get('mv')==0:
            r=wait_control(3,'auto'+tag)
            if r[0]!='ok':release();return r
            continue
        p=drv.pos();x,y=p
        if x is None:time.sleep(.03);continue
        if abs(x-tx)<=tol and abs(y-ty)<=tol:
            release();return ('ok',rm,p)
        keys=set()
        if x<tx-tol:keys.add('right')
        elif x>tx+tol:keys.add('left')
        if y<ty-tol:keys.add('down')
        elif y>ty+tol:keys.add('up')
        if p==last:
            stall+=1
            if stall>10:
                jig+=1
                if 'left' in keys or 'right' in keys:keys.add('down' if jig%2 else 'up')
                else:keys.add('right' if jig%2 else 'left')
                if stall>28:stall=0
        else:stall=0
        last=p
        kk=tuple(sorted(keys))
        if kk!=cur:setkeys(keys);cur=kk
        time.sleep(.024)
    release();return ('timeout',drv.st().get('room_name'),drv.pos())
def way(points,tol=2.5,timeout=10):
    for wp in points:
        r=osnav(wp[0],wp[1],tol=tol,timeout=timeout,tag=str(wp))
        log('wp',wp,r)
        if r[0]!='ok':return r
    return ('ok',drv.st().get('room_name'),drv.pos())
def hold(keys,sec,tag='hold'):
    log('hold',tag,keys,sec,'pre',drv.pos())
    setkeys(keys);time.sleep(sec);release();time.sleep(.08)
    log('post',tag,drv.pos(),'mv',drv.st().get('mv'),'in',drv.st().get('interact'))
def main():
    drv.attach();_focus_game();release()
    log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'items',drv.st().get('items_csv'))
    if drv.st().get('room_name')!='room_fire6':return 2
    # Phase 1: leave the east shaft, drop below the y320 lip, then cross west to the lower left-facing vent.
    r=way([(760,355),(739,372),(724,303),(690,302),(680,285)],tol=3,timeout=10)
    log('pre-leftvent',r)
    if r[0] not in ('ok','timeout'):return 3
    # Press into the x660/y300 left vent at foot height. If one row misses, scan nearby rows.
    triggered=False
    for row in (285,282,288,292,278,295):
        rr=osnav(668,row,tol=2,timeout=5,tag='leftvent')
        log('leftvent try row',row,rr,'pos',drv.pos(),'mv',drv.st().get('mv'),'in',drv.st().get('interact'))
        w=wait_control(2.2,'leftfly')
        log('leftfly result',w)
        p=drv.pos()
        if p[0] and p[0]<580:
            triggered=True;break
        # if no trigger, reposition east of the vent and try next row
        osnav(682,row,tol=2,timeout=4,tag='reposition')
    if not triggered:
        log('LEFTVENT failed',drv.pos());drv.shot('runs/devin_swe1/fire6_leftvent_failed.png');return 4
    log('PHASE1_DONE',drv.pos(),'hp',drv.st().get('hp'))
    drv.shot('runs/devin_swe1/fire6_phase1_done.png')
    return 0
if __name__=='__main__':sys.exit(main())
