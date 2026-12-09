import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv,rlib
drv.attach()
def logp(*a):print(time.strftime('%H:%M:%S'),*a,flush=True)
def hold(keys,sec):
    for k in keys:rlib._os_key(k,True)
    t0=time.time()
    while time.time()-t0<sec:
        s=drv.st()
        if s.get('in_battle') or s.get('room_name')=='room_battle':
            for k in keys:rlib._os_key(k,False)
            rlib.fleeif()
            for k in keys:rlib._os_key(k,True)
            continue
        if s.get('dialogue') or s.get('choicer'):
            for k in keys:rlib._os_key(k,False)
            drv.tap('z',0.2);time.sleep(0.15)
            for k in keys:rlib._os_key(k,True)
            continue
        time.sleep(0.1)
    for k in keys:rlib._os_key(k,False)
def probe(tag,keys,sec):
    logp(tag,'start',drv.pos())
    last=None;stall=0
    t0=time.time()
    for k in keys:rlib._os_key(k,True)
    while time.time()-t0<sec:
        s=drv.st()
        if s.get('in_battle') or s.get('room_name')=='room_battle':
            for k in keys:rlib._os_key(k,False)
            rlib.fleeif()
            for k in keys:rlib._os_key(k,True)
        p=drv.pos()
        if p!=last:
            logp(tag,p);last=p;stall=0
        else:
            stall+=1
            if stall>25:
                logp(tag,'STALLED at',p);break
        time.sleep(0.2)
    for k in keys:rlib._os_key(k,False)
    logp(tag,'end',drv.pos())
# current pos should be on the bank. try west first
probe('WEST',['left','down'],6)
probe('WEST2',['left'],6)
probe('BACK',['right'],4)
probe('EAST',['right','down'],6)
probe('EAST2',['right'],8)
probe('NORTHATWEST',['up'],4)
logp('final',drv.pos())
