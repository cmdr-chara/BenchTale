import sys,time,json
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def log(*a): print(*a,flush=True)
def fleeif():
    if drv.ib(): drv.flee()
def nav(tx,ty,maxit=110,tol=2):
    for i in range(maxit):
        fleeif()
        p=drv.pos()
        if p[0] is None: time.sleep(0.2); continue
        dx=tx-p[0]; dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol: return True
        if abs(dx)>tol and abs(dy)>tol:
            drv.osk('right' if dx>0 else 'left',0.07); drv.osk('down' if dy>0 else 'up',0.07)
        elif abs(dx)>tol: drv.osk('right' if dx>0 else 'left',0.09)
        else: drv.osk('down' if dy>0 else 'up',0.09)
    return False
def boards():
    b=drv.st().get('boards') or ''
    out=[]
    for t in b.split(';'):
        if '|' in t:
            x,y=t.split('|'); out.append((int(float(x)),int(float(y))))
    return out
def carrying():
    p=drv.pos()
    if p[0] is None:return False
    return any(abs(bx-p[0])<=10 and abs(by-p[1])<=14 for bx,by in boards())
PATCH={(340,200),(380,200),(340,240),(380,240)}
def patchseeds(): return sorted(b for b in boards() if b in PATCH)
def waterseeds():
    p=drv.pos()
    return sorted(b for b in boards() if b not in PATCH and not (p[0] is not None and abs(b[0]-p[0])<=10 and abs(b[1]-p[1])<=14))
def lane140(): return sorted(b[0] for b in boards() if b[1]==140 and b[0]<300)
def pick(seed):
    if carrying(): return True
    for attempt in range(7):
        fleeif()
        nav(seed[0],seed[1]+13,maxit=100)
        drv.osk('up',0.08); time.sleep(0.12)
        drv.tap('z',0.4); time.sleep(0.65)
        if carrying():
            log('PICK ok',seed,'attempt',attempt,'pos',drv.pos())
            return True
    log('PICK FAIL',seed,'pos',drv.pos(),'boards',sorted(boards()))
    return False
def throwpos130():
    # proven route from lane140c: approach on row 144, push west to bank cap, then servo north at x281.
    nav(350,144,maxit=110)
    for attempt in range(3):
        _os_key('left',True); time.sleep(2.0); _os_key('left',False); time.sleep(0.2)
        p=drv.pos()
        if p[0] is not None and p[0]<300: break
        nav(360,144,maxit=60)
    nav(281,130,maxit=90)
    _os_key('left',True); time.sleep(0.12); _os_key('left',False); time.sleep(0.2)
    return drv.pos()
def throw_at_current():
    before=drv.pos()
    drv.tap('z',0.5); time.sleep(1.45)
    after=drv.pos()
    ok=not carrying()
    log('THROW try at',before,'postpos',after,'deployed',ok,'boards',sorted(boards()))
    return ok
log('START room',drv.st().get('room_name'),'pos',drv.pos(),'boards',sorted(boards()),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'))
if drv.st().get('room_name')!='room_water5':
    log('FATAL not water5'); sys.exit(1)
# Build the proven 3-seed lane-140 chain. Leave one patch seed for the connection scan.
seed_order=[(340,200),(380,200),(340,240)]
for seed in seed_order:
    if len(lane140())>=3: break
    if seed not in patchseeds():
        log('skip missing patch seed',seed); continue
    if not pick(seed): continue
    p=throwpos130()
    log('at lane140 throwpos',p,'carrying',carrying())
    for retry in range(4):
        if throw_at_current(): break
        _os_key('left',True); time.sleep(0.1); _os_key('left',False); time.sleep(0.25)
    log('after seed',seed,'lane140',lane140(),'water',waterseeds(),'carrying',carrying())
log('CHAIN3 lane140',lane140(),'boards',sorted(boards()))
if len(lane140())<3:
    log('FATAL chain3 incomplete'); sys.exit(1)
# Pick fourth seed.
fourth=(380,240)
if fourth not in patchseeds():
    rem=patchseeds()
    if rem: fourth=rem[0]
log('fourth source',fourth,'patchseeds',patchseeds())
if not pick(fourth):
    log('FATAL fourth pick failed'); sys.exit(1)
# Carry north, then scan exact west-facing deployment positions. Lane-140 rows first,
# then operator-specified y142-160 control rows. Every loop bounded.
nav(350,144,maxit=110)
scan_rows=[122,126,130,134,138,142,150,160]
scan_x=[290,288,286,292,294,284,296,300,305,281]
deployed=False
for ry in scan_rows:
    if deployed: break
    for rx in scan_x:
        if deployed or not carrying(): break
        fleeif()
        oknav=nav(rx,ry,maxit=55,tol=1)
        pre=drv.pos()
        # Short west pulse to face west; measure again after the pulse because it may move 1-3px.
        _os_key('left',True); time.sleep(0.035); _os_key('left',False); time.sleep(0.16)
        actual=drv.pos()
        if actual[0] is None: continue
        before_boards=sorted(boards())
        drv.tap('z',0.45); time.sleep(1.5)
        now_boards=sorted(boards())
        deployed=not carrying()
        log('SCAN row',ry,'targetx',rx,'navok',oknav,'pre',pre,'actual',actual,'deployed',deployed,'boards',now_boards)
        if deployed:
            new=[b for b in now_boards if b not in before_boards]
            log('DEPLOYED_NEW_OR_MOVED',new,'lane140',lane140(),'water',waterseeds())
            break
log('SCAN_DONE deployed',deployed,'carrying',carrying(),'pos',drv.pos(),'lane140',lane140(),'boards',sorted(boards()),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'))
