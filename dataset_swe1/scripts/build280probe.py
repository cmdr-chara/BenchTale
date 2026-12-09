import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a):print(*a,flush=True)
def boards():
    b=drv.st().get('boards')
    if not b:return []
    return [(int(float(p.split('|')[0])),int(float(p.split('|')[1]))) for p in b.split(';') if p]
def fleeif():
    if drv.ib():drv.flee()
def dead():return drv.st().get('room_name')=='room_gameover'
def nav(tx,ty,maxit=90,tol=2):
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
def carried():
    pp=drv.pos()
    if pp[0] is None:return False
    return any(abs(b[0]-pp[0])<=10 and abs(b[1]-pp[1])<=14 for b in boards())
def water280():
    return sorted([b[0] for b in boards() if b[1]==280 and b[0]<300])
def patchleft():
    pp=drv.pos()
    out=[]
    for b in boards():
        if b[0]>=330 and 190<=b[1]<=250:
            if pp[0] is not None and abs(b[0]-pp[0])<=10 and abs(b[1]-pp[1])<=14:continue
            out.append(b)
    return out
def pickmulti(sx,sy):
    if carried():return True
    for ax,ay,face in ((sx,sy+12,'up'),(sx,sy+13,'up'),(sx+12,sy,'left'),(sx-12,sy,'right'),(sx,sy-12,'down'),(sx-1,sy+11,'up')):
        nav(ax,ay,maxit=50)
        for _ in range(6):
            p=drv.pos()
            if p[0] is None:break
            dx=ax-p[0];dy=ay-p[1]
            if abs(dx)<=1 and abs(dy)<=1:break
            if abs(dx)>1:drv.osk('right' if dx>0 else 'left',0.05)
            elif abs(dy)>1:drv.osk('down' if dy>0 else 'up',0.05)
        drv.osk(face,0.06);time.sleep(0.15)
        drv.tap('z',0.3);time.sleep(0.8)
        if carried():
            log('picked',sx,sy)
            return True
    return False
def throwlane(ty):
    nav(281,ty,maxit=70)
    for _ in range(10):
        p=drv.pos()
        if p[0] is None:break
        if p[0]==281 and abs(p[1]-ty)<=1:break
        dx=281-p[0];dy=ty-p[1]
        if dx!=0:drv.osk('right' if dx>0 else 'left',0.04)
        elif dy!=0:drv.osk('down' if dy>0 else 'up',0.04)
    p=drv.pos()
    drv.osk('left',0.1);time.sleep(0.12)
    drv.tap('z',0.25);time.sleep(1.6)
    log('thrown at',p,'water280',water280())
    return not carried()
for rnd in range(5):
    fleeif()
    if dead():log('DIED');sys.exit(1)
    if len(water280())>=4:break
    if not carried():
        cands=patchleft()
        if not cands:log('no patch seeds');break
        cands.sort(key=lambda b:-b[1])
        got=False
        for c in cands:
            if pickmulti(*c):got=True;break
        if not got:continue
    if carried():
        throwlane(280)
log('FINAL water280',water280(),'boards',boards())
