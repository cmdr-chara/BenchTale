import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv,rlib
from undertale_bench.ipc import _os_key
drv.attach()
def logp(*a):print(time.strftime('%H:%M:%S'),*a,flush=True)
def hold(keys,sec,tag=''):
    logp(tag,'start',drv.pos(),'keys',keys)
    last=None;stall=0
    for k in keys:_os_key(k,True)
    t0=time.time()
    while time.time()-t0<sec:
        s=drv.st()
        if s.get('in_battle') or s.get('room_name')=='room_battle':
            for k in keys:_os_key(k,False)
            rlib.fleeif()
            for k in keys:_os_key(k,True)
        r=drv.st().get('room_name')
        if r!='room_water_onionsan':
            for k in keys:_os_key(k,False)
            logp(tag,'ROOM LEFT ->',r,drv.pos());return False
        p=drv.pos()
        if p!=last and p[0]:
            logp(tag,p);last=p;stall=0
        else:
            stall+=1
            if stall>30:logp(tag,'STALL',p);break
        time.sleep(0.15)
    for k in keys:_os_key(k,False)
    logp(tag,'end',drv.pos())
    return True
hold(['right'],5,'PURE-EAST')
hold(['right','down'],3,'EAST-DOWN')
hold(['right'],4,'EAST2')
hold(['right','up'],3,'EAST-UP')
logp('final',drv.pos())
drv.shot('runs/devin_swe1/osan_probe_end.png')
