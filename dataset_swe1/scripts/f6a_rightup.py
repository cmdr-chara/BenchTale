import sys,os,time
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,rlib
from undertale_bench.ipc import _os_key

def log(*a):print(*a,flush=True)
def hold(keys,dur,rate=0.06):
    for k in keys:_os_key(k,True)
    t0=time.time()
    while time.time()-t0<dur:
        yield
        time.sleep(rate)
    for k in keys:_os_key(k,False)
    time.sleep(0.08)

def holdlog(keys,dur,tag):
    log('hold',tag,keys,dur,'pre',drv.pos())
    for _ in hold(keys,dur):
        s=drv.st();log(' ',drv.pos(),'mv',s.get('mv'),'in',s.get('interact'),'room',s.get('room_name'))
        if s.get('room_name')!='room_fire6A':return False
    s=drv.st();log(' post',drv.pos(),s.get('room_name'),'mv',s.get('mv'),'in',s.get('interact'))
    return s.get('room_name')=='room_fire6A'

def wait_control(maxt=4):
    t0=time.time()
    while time.time()-t0<maxt:
        s=drv.st();log(' wait',drv.pos(),'mv',s.get('mv'),'in',s.get('interact'),'room',s.get('room_name'))
        if s.get('room_name')!='room_fire6A':return False
        if time.time()-t0>0.5 and s.get('mv')==1 and s.get('interact')==0:return True
        time.sleep(0.08)
    return True

def activate_vent():
    # assumes near central entry x300-313,y130. Step left to x283 then north onto vent.
    holdlog(['left'],0.35,'vent-left')
    holdlog(['up'],0.42,'vent-up')
    wait_control(4)
    return drv.pos()

def return_loop():
    # from left landing: step onto west conveyor, then let it carry back toward center.
    holdlog(['left'],0.75,'return-left')
    t0=time.time()
    while time.time()-t0<5:
        p=drv.pos();log(' conveyor',p)
        if p[0] and p[0]>220 and p[1] and p[1]<150:return True
        time.sleep(0.15)
    return True

def main():
    drv.attach()
    log('START',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'items',drv.st().get('items_csv'))
    right=False
    for attempt in range(5):
        p=drv.pos()
        # recover to central lower entry if needed
        if p[0] is not None and not (285<=p[0]<=316 and 124<=p[1]<=136):
            log('recovering central from',p)
            if p[0]<200 and p[1]<110:return_loop()
            rlib.nav(300,130,tol=5,timeout=6,heal=False)
        log('activation attempt',attempt,'at',drv.pos())
        p=activate_vent()
        log('LAND',p)
        drv.shot('runs/devin_swe1/f6a_attempt%d.png'%attempt)
        if p[0] and p[0]>330:
            right=True;break
        if p[0] and p[0]<220:
            return_loop()
    if not right:
        log('FAILED right activation');return 4
    # move through right alcove and down/right metal stair to vertical column.
    # closed-loop waypoints on orange floor first
    for tgt in [(385,67),(436,67),(436,100)]:
        r=rlib.nav(tgt[0],tgt[1],tol=3,timeout=6,heal=False)
        log('wp',tgt,'got',r)
    # push right, letting geometry/conveyor slope carry southeast
    if not holdlog(['right'],0.75,'to-column'):return 5
    # if not yet around x500,y150, continue with right/down pressure briefly
    p=drv.pos();log('pre-up-column pos',p)
    if p[0] and p[0]<490:
        holdlog(['right','down'],0.35,'se-column')
    drv.shot('runs/devin_swe1/f6a_before_upcol.png')
    # decisive test: ascend the far-right vertical metal column
    if not holdlog(['up'],1.5,'UP-COLUMN'):return 6
    drv.shot('runs/devin_swe1/f6a_after_upcol_test.png')
    log('after up',drv.pos())
    # passive observe briefly, then try further up/right/up if still in room
    for _ in hold([],0.001):pass
    for i in range(12):
        s=drv.st();log('passup',i,drv.pos(),s.get('room_name'),'mv',s.get('mv'),'in',s.get('interact'))
        if s.get('room_name')!='room_fire6A':break
        time.sleep(0.1)
    log('FINAL',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'items',drv.st().get('items_csv'))
    return 0
if __name__=='__main__':sys.exit(main())
