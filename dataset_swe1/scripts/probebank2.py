import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv,rlib
from undertale_bench.ipc import _os_key
drv.attach()
def logp(*a):print(time.strftime('%H:%M:%S'),*a,flush=True)
def holdkeys(keys,sec):
    for k in keys:_os_key(k,True)
    t0=time.time()
    while time.time()-t0<sec:
        s=drv.st()
        if s.get('in_battle') or s.get('room_name')=='room_battle':
            for k in keys:_os_key(k,False)
            rlib.fleeif()
            for k in keys:_os_key(k,True)
        elif s.get('dialogue') or s.get('choicer'):
            for k in keys:_os_key(k,False)
            drv.tap('z',0.2)
            for k in keys:_os_key(k,True)
        time.sleep(0.1)
    for k in keys:_os_key(k,False)
def moveto_x(tx):
    t0=time.time()
    while time.time()-t0<8:
        p=drv.pos()
        if p[0] is None:break
        if abs(p[0]-tx)<3:return True
        k='right' if p[0]<tx else 'left'
        _os_key(k,True);time.sleep(0.3);_os_key(k,False)
    return False
def trydown(x):
    logp('moveto x',x,drv.pos())
    moveto_x(x)
    p0=drv.pos()
    logp('at',p0,'trying down')
    holdkeys(['down'],2.5)
    p1=drv.pos()
    logp('after down:',p1,'delta',None if not p1[1] or not p0[1] else p1[1]-p0[1])
    return p1
# try descent at several x lanes along the pocket
for x in [983,970,950,930,918]:
    p=trydown(x)
    if p[1] and p[1]>380:
        logp('DESCENT FOUND at x',x,p);break
    # return to bank row if drifted
logp('final',drv.pos())
# also try north at each x in case passage north exists
for x in [983,960,940,920]:
    moveto_x(x)
    p0=drv.pos()
    holdkeys(['up'],2.5)
    p1=drv.pos()
    logp('north test x',x,p0,'->',p1)
    if p1[1] and p1[1]<330:
        logp('NORTH PASSAGE at x',x);break
logp('end',drv.pos())
