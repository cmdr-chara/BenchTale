# decisive probes: (1) push east from north plateau end into starry black;
# (2) probe south of y470 on south island; (3) probe channel crossing east lanes.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,dead

def battlecheck():
    s=drv.st()
    return s.get('in_battle') or s.get('room_name')=='room_battle'

def pos():return drv.pos()

def pushlog(keys,sec,tag):
    t0=time.time()
    while time.time()-t0<sec:
        if dead():return
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('room_name')!='room_water12':return
        diag(keys,0.25)
    log('probe',tag,'end',pos())

def gonav(x,y,timeout=15):
    t0=time.time()
    while time.time()-t0<timeout:
        if dead():return
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('room_name')!='room_water12':return
        nav(x,y,tol=4,timeout=1.0,heal=False)
        p=pos()
        if p[0] is not None and abs(p[0]-x)<6 and abs(p[1]-y)<6:return

def main():
    drv.attach()
    log('w12probe start',pos())
    # 1) north plateau: go to (560,120) then push east hard into starry area
    gonav(560,120)
    log('at plateau end area',pos())
    for i in range(4):
        pushlog(['right'],3.0,'plateau-east-%d'%i)
        p=pos()
        if p[0] and p[0]>620:
            log('STARRY FLOOR WALKABLE east progress',p);break
        pushlog(['up'],0.8,'nudge-up')
    # 2) pier region east: try crossing channel east of pier along water edge y143-255
    gonav(600,200)
    pushlog(['right'],4.0,'channelnorth-east')
    # 3) south island: probe south past 470 at several x
    for x in (200,400,600,698):
        gonav(x,460)
        pushlog(['down'],3.0,'south-probe-x%d'%x)
        pushlog(['right','down'],2.5,'se-probe-x%d'%x)
    # 4) east edge: probe every y lane 260-560 in steps, pushing right
    for y in range(260,561,30):
        gonav(690,y,timeout=8)
        pushlog(['right'],2.2,'eastwall-y%d'%y)
    log('w12probe end',pos())
    return 0
