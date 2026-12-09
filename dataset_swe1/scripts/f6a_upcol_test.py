import sys,os,time
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,rlib
from undertale_bench.ipc import _os_key

def log(*a):print(*a,flush=True)
def keysdown(keys):
    for k in keys:_os_key(k,True)
def keysup(keys):
    for k in keys:_os_key(k,False)
def hold(keys,dur,tag='',rate=0.07):
    log('HOLD',tag,keys,dur,'pre',drv.pos())
    keysdown(keys);t0=time.time()
    while time.time()-t0<dur:
        s=drv.st();log(' %.2f'%(time.time()-t0),drv.pos(),'mv',s.get('mv'),'in',s.get('interact'),'room',s.get('room_name'))
        if s.get('room_name')!='room_fire6A':break
        time.sleep(rate)
    keysup(keys);time.sleep(0.12)
    s=drv.st();log(' POST',tag,drv.pos(),s.get('room_name'),'mv',s.get('mv'),'in',s.get('interact()))
    return s.get('room_name')=='room_fire6A'

def waitland(maxt=4):
    t0=time.time()
    while time.time()-t0<maxt:
        s=drv.st();log(' landwait',drv.pos(),'mv',s.get('mv'),'in',s.get('interact()))
        if time.time()-t0>0.5 and s.get('mv')==1 and s.get('interact')==0:return drv.pos()
        time.sleep(0.08)
    return drv.pos()

def activate():
    # start around x313,y130; exact measured sequence
    hold(['left'],0.35,'ventleft')
    hold(['up'],0.42,'ventup')
    p=waitland();log('LANDED',p);return p

def main():
    drv.attach();log('START',drv.st().get('room_name'),drv.pos())
    # recover downward to central entry if near top shaft
    p=drv.pos()
    if p[1] and p[1]<120:
        hold(['down'],0.8,'recover-down')
    if p[0] and p[0]<290:
        hold(['right'],0.35,'recover-right')
    log('pre activation',drv.pos())
    p=activate()
    if not (p[0] and p[0]>330):
        log('not right landing, abort',p);return 2
    # measured alcove positioning and metal structure path from successful manual probe
    seq=[(['left'],0.16,'alignleft'),(['up'],0.22,'alignup'),(['right'],0.55,'topright'),(['down'],0.35,'downdist'),(['right'],0.55,'right-column')]
    for keys,dur,tag in seq:
        if not hold(keys,dur,tag):return 3
    drv.shot('runs/devin_swe1/f6a_upcol_before.png')
    # Now decisive probes at the column: first pure UP.
    hold(['up'],1.25,'upcolumn')
    drv.shot('runs/devin_swe1/f6a_upcol_afterup.png')
    # Try right/up diagonal briefly if pure up stalls.
    hold(['up','right'],0.8,'uprightcol')
    drv.shot('runs/devin_swe1/f6a_upcol_afterur.png')
    log('FINAL',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'objs',drv.st().get('objs'))
    return 0
if __name__=='__main__':sys.exit(main())
