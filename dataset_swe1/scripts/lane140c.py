import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def fleeif():
    if drv.ib():drv.flee()
def nav(tx,ty,maxit=110,tol=2):
    for i in range(maxit):
        fleeif()
        p=drv.pos()
        if p[0] is None:time.sleep(0.2);continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        if abs(dx)>tol and abs(dy)>tol:
            drv.osk('right' if dx>0 else 'left',0.07);drv.osk('down' if dy>0 else 'up',0.07)
        elif abs(dx)>tol:drv.osk('right' if dx>0 else 'left',0.09)
        else:drv.osk('down' if dy>0 else 'up',0.09)
    return False
def boards():
    b=drv.st().get('boards') or ''
    out=[]
    for t in b.split(';'):
        if '|' in t:
            x,y=t.split('|');out.append((int(x),int(y)))
    return out
def carrying():
    p=drv.pos()
    if p[0] is None:return False
    for bx,by in boards():
        if abs(bx-p[0])<=10 and abs(by-p[1])<=14:return True
    return False
PATCH={(340,200),(380,200),(340,240),(380,240)}
def patchseeds():
    return sorted(b for b in boards() if b in PATCH)
# reset at bell
nav(434,95,maxit=110)
drv.osk('up',0.1);time.sleep(0.1)
drv.tap('z',0.4);time.sleep(0.8)
print('post reset',sorted(boards()),flush=True)
def throwpos():
    # get to west cap: press west at row 142-146 (open), then north to 130 at x281
    nav(350,144,maxit=110)
    for attempt in range(3):
        _os_key('left',True);time.sleep(2.2);_os_key('left',False);time.sleep(0.2)
        p=drv.pos()
        if p[0]<300:break
        nav(360,144,maxit=60)
    nav(281,130,maxit=90)
    _os_key('left',True);time.sleep(0.3);_os_key('left',False);time.sleep(0.3)
    return drv.pos()
for seed in [(340,200),(380,200),(340,240),(380,240)]:
    if seed not in patchseeds():
        continue
    if carrying():
        print('already carrying, skip pick logic error',flush=True)
    ok=False
    for attempt in range(6):
        nav(seed[0],seed[1]+13,maxit=100)
        drv.osk('up',0.08);time.sleep(0.12)
        drv.tap('z',0.4);time.sleep(0.6)
        if carrying():ok=True;break
    print('pick',seed,'ok',ok,flush=True)
    if not ok:continue
    p=throwpos()
    print('throwpos',p,flush=True)
    for t in range(4):
        drv.tap('z',0.5);time.sleep(1.4)
        if not carrying():
            print('thrown boards',sorted(boards()),flush=True)
            break
        _os_key('left',True);time.sleep(0.2);_os_key('left',False);time.sleep(0.3)
    if carrying():
        print('THROW FAILED seed still carried',flush=True)
print('FINAL boards',sorted(boards()),flush=True)
