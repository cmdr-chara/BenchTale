import sys,time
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
        if drv.st().get('dialogue') or drv.st().get('choicer'):
            return True  # phone/cutscene: finish_doorc owns advancing it
        p=drv.pos()
        if p[0] is None: time.sleep(0.2); continue
        dx=tx-p[0]; dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol: return True
        if abs(dx)>tol and abs(dy)>tol:
            drv.osk('right' if dx>0 else 'left',0.07); drv.osk('down' if dy>0 else 'up',0.07)
        elif abs(dx)>tol: drv.osk('right' if dx>0 else 'left',0.09)
        else: drv.osk('down' if dy>0 else 'up',0.09)
    return False
def way(points,maxit=110):
    for p in points:
        if not nav(p[0],p[1],maxit=maxit):
            log('waypoint fail',p,'pos',drv.pos()); return False
    return True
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
def lane220(): return sorted(b[1] for b in boards() if b[0]==220)
def pick(seed):
    if carrying(): return True
    for attempt in range(7):
        fleeif()
        # approach from south first, with side fallbacks
        for ax,ay,face in ((seed[0],seed[1]+13,'up'),(seed[0]+12,seed[1],'left'),(seed[0]-12,seed[1],'right'),(seed[0],seed[1]-12,'down')):
            nav(ax,ay,maxit=75)
            drv.osk(face,0.055); time.sleep(0.13)
            drv.tap('z',0.35); time.sleep(0.65)
            if carrying():
                log('PICK ok',seed,'via',ax,ay,face,'pos',drv.pos())
                return True
    log('PICK FAIL',seed,'pos',drv.pos(),'boards',sorted(boards()))
    return False
def ring_reset():
    # Proven approach: pass east of the x341 obstacle, then north at x434.
    way([(350,144),(434,150),(434,94)],maxit=100)
    for attempt in range(5):
        drv.osk('up',0.08); time.sleep(0.12)
        drv.tap('z',0.4); time.sleep(2.0)
        # fade/recreation takes several seconds; bounded wait
        t0=time.time()
        while time.time()-t0<12 and len(patchseeds())<4:
            time.sleep(0.5); fleeif()
        log('reset attempt',attempt,'patch',patchseeds(),'boards',sorted(boards()),'pos',drv.pos())
        if len(patchseeds())==4 and not carrying(): return True
    return False
def goto_throwspot():
    # Vertical corridor at x290 connects platform to row-346 artery; dock surface is x220,y346.
    ok=way([(290,250),(290,346),(220,346)],maxit=100)
    # fine servo onto x220/y346
    for _ in range(45):
        p=drv.pos()
        if p[0] is None: break
        if abs(p[0]-220)<=1 and abs(p[1]-346)<=1: break
        if abs(p[0]-220)>1: drv.osk('right' if p[0]<220 else 'left',0.04)
        elif abs(p[1]-346)>1: drv.osk('down' if p[1]<346 else 'up',0.04)
    log('throwspot nav',ok,'pos',drv.pos())
    return drv.pos()
def throw_north():
    # Face up with a short pulse; measure after because facing input can move slightly.
    _os_key('up',True); time.sleep(0.035); _os_key('up',False); time.sleep(0.18)
    actual=drv.pos()
    before=sorted(boards())
    drv.tap('z',0.45); time.sleep(1.8)
    now=sorted(boards())
    ok=not carrying()
    log('NTHROW actual',actual,'deployed',ok,'boards',now,'lane220',lane220())
    return ok,actual,before,now
log('START pos',drv.pos(),'boards',sorted(boards()),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'))
if drv.st().get('room_name')!='room_water5': log('FATAL not water5'); sys.exit(1)

# Fast path when the deterministic x220 vertical bridge already exists
# (for example after a failed post-build navigation attempt). Do NOT bell-reset
# and destroy it. The correct entry is westward from the east bank at row 210;
# rowing north from the throw dock is a dead pocket.
if len(lane220())>=4:
    log('BRIDGE ALREADY BUILT - crossing via row210',lane220(),'pos',drv.pos())
    # Return to the row-346 artery, then north along the x290 corridor.
    way([(220,346),(290,346),(290,250)],maxit=100)
    nav(290,210,maxit=90,tol=2)
    for k in range(18):
        fleeif()
        a=drv.pos()
        drv.osk('left',0.18)
        b=drv.pos()
        if k%4==0: log('row210 west',a,'->',b)
        if b[0] is not None and b[0]<=222: break
    log('row210 cap',drv.pos())
    for target in [(218,178),(218,163),(200,151),(182,139),(161,121)]:
        ok=nav(target[0],target[1],maxit=100,tol=3)
        log('cross route target',target,'ok',ok,'pos',drv.pos(),'room',drv.st().get('room_name'))
    log('CROSS_PHASE_DONE',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
    sys.exit(0)
if not ring_reset():
    log('FATAL reset failed'); sys.exit(1)
seed_order=[(340,200),(380,200),(340,240),(380,240)]
for idx,seed in enumerate(seed_order):
    if len(lane220())>=4: break
    if seed not in patchseeds():
        log('missing seed',seed,'patch',patchseeds()); continue
    # navigate from bell/throwspot area back onto east platform, then pick.
    if not pick(seed): continue
    goto_throwspot()
    deployed=False
    # primary exact spot, then tiny local bounded scan if needed
    for tx,ty in [(220,346),(220,343),(220,349),(218,346),(222,346),(220,340),(220,352),(240,346)]:
        if not carrying(): break
        nav(tx,ty,maxit=55,tol=1)
        ok,actual,before,now=throw_north()
        if ok:
            deployed=True
            break
    log('after',idx,seed,'deployed',deployed,'lane220',lane220(),'boards',sorted(boards()),'carrying',carrying())
    if not deployed:
        log('FATAL deployment failed for',seed); sys.exit(1)
log('BUILD_DONE lane220',lane220(),'boards',sorted(boards()),'pos',drv.pos(),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'))
if len(lane220())<4:
    log('FATAL vertical chain incomplete'); sys.exit(1)
# Crossing test: return to dock column and push north in bounded increments, logging exact caps.
way([(290,346),(220,346)],maxit=80)
for leg in range(10):
    fleeif()
    a=drv.pos()
    drv.osk('up',0.55)
    b=drv.pos()
    log('cross north leg',leg,a,'->',b)
    if b[1] is not None and b[1]<250: break
# try servoing to north end, then west into the pocket / doorC approach.
nav(220,180,maxit=90,tol=3)
log('north end pos',drv.pos())
nav(180,160,maxit=80,tol=3)
log('west dismount probe',drv.pos())
nav(115,90,maxit=100,tol=3)
log('doorC approach',drv.pos(),'room',drv.st().get('room_name'))
# push north into door if close
for i in range(12):
    if drv.st().get('room_name')!='room_water5': break
    drv.osk('up',0.35); time.sleep(0.15)
log('FINAL room',drv.st().get('room_name'),'pos',drv.pos(),'boards',sorted(boards()),'hp',drv.st().get('hp'),'kills',drv.st().get('kills'),'plot',drv.st().get('plot'))
