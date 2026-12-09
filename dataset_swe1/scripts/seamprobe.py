import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,nav
drv.attach()
def log(*a):print(*a,flush=True)
# assumes player is ON the bridge. systematic seam dismount rows 255-290.
# first measure bridge surface rows at x220
log('start',drv.pos())
for sy in (258,262,266,270,274,278,282,286,255,290):
    nav.fleeif()
    # reposition onto bridge east portion x210-230
    for _ in range(90):
        x,y=drv.pos()
        if x is None:break
        if 205<=x<=235:break
        if x>235:drv.osk('left',0.12)
        else:drv.osk('right',0.12)
    # align row
    for _ in range(100):
        x,y=drv.pos()
        if y is None:break
        if abs(y-sy)<2:break
        if y<sy:drv.osk('down',0.03)
        else:drv.osk('up',0.03)
        time.sleep(0.03)
    a=drv.pos()
    # push west hard with vertical jitter to slide along seams
    xm=999
    for t in range(40):
        nav.fleeif()
        x,y=drv.pos()
        if x is None:continue
        xm=min(xm,x)
        if x<180:break
        nav.diag(['left'],0.2)
        if t%3==1:nav.diag(['left','down'],0.1)
        elif t%3==2:nav.diag(['left','up'],0.1)
    b=drv.pos()
    log('seam',sy,a,'-> westmin',xm,'end',b)
    if xm<180:
        log('*** DISMOUNTED at seam',sy)
        break
log('done',drv.pos())
drv.shot('runs/devin_swe1/seamend.png')
