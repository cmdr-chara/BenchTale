import sys,time,re
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a):print(*a,flush=True)
def nav(tx,ty,maxit=100,tol=2):
    for i in range(maxit):
        if drv.ib():drv.flee()
        ss=drv.st()
        if ss.get('dialogue') or ss.get('choicer'):
            drv.tap('z',0.16);time.sleep(0.55)
            continue
        p=drv.pos()
        if p[0] is None:time.sleep(0.2);continue
        dx=tx-p[0];dy=ty-p[1]
        if abs(dx)<=tol and abs(dy)<=tol:return True
        if abs(dx)>tol and abs(dy)>tol:
            drv.osk('right' if dx>0 else 'left',0.07);drv.osk('down' if dy>0 else 'up',0.07)
        elif abs(dx)>tol:drv.osk('right' if dx>0 else 'left',0.09)
        else:drv.osk('down' if dy>0 else 'up',0.09)
    return False
log('start',drv.pos(),'dialogue',drv.st().get('dialogue'),'choicer',drv.st().get('choicer'))
# Advance Papyrus phone call. Every loop bounded; z both completes typewriter and accepts the default choicer answer.
for i in range(45):
    s=drv.st()
    if not s.get('dialogue') and not s.get('choicer') and not s.get('interact'):
        break
    if drv.ib():drv.flee()
    drv.tap('z',0.16)
    time.sleep(0.75)
    if i%5==0 or s.get('choicer'):
        log('adv',i,'dialogue',s.get('dialogue'),'choicer',s.get('choicer'),'choice',s.get('choice'),'interact',s.get('interact'))
# extra settle
for i in range(12):
    s=drv.st()
    if not s.get('dialogue') and not s.get('choicer'):break
    drv.tap('z',0.15);time.sleep(0.5)
log('post phone',drv.pos(),'dialogue',drv.st().get('dialogue'),'choicer',drv.st().get('choicer'),'interact',drv.st().get('interact'))
# Walk west around the x140/y80 wall, then north through doorC.
for target in [(120,121),(110,100),(110,82),(110,70)]:
    ok=nav(*target,maxit=100,tol=3)
    log('target',target,'ok',ok,'pos',drv.pos(),'room',drv.st().get('room_name'))
    if drv.st().get('room_name')!='room_water5':break
for i in range(16):
    if drv.st().get('room_name')!='room_water5':break
    before=(drv.st().get('room_name'),drv.pos())
    drv.osk('up',0.38);time.sleep(0.15)
    log('doorpush',i,before,'->',drv.st().get('room_name'),drv.pos())
    if drv.st().get('room_name')!='room_water5':break
s=drv.st()
log('FINAL',s.get('room_name'),drv.pos(),'hp',s.get('hp'),'kills',s.get('kills'),'plot',s.get('plot'),'objs',s.get('objs'))
