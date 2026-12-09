# water12 position-aware state machine. Geometry (empirically mapped):
#  - south island x41-698 y263-470, lobe entry slide at x400,y465 going right+down
#  - lobe corridor x578-600 descends to y659+; west bank open y578-620 up to x719
#  - channel1 arm x720-760 full depth; PIER x760-880 walkable y510-625
#  - east bank descends SE to bottom lane y689; bottom lane east open x880-1100
#  - second channel x1120-1238 full height blocking x1103 - DO NOT cross, go north
#  - north strip x890-1100 walkable y260-690; horizontal channel y143-255 on top
#  - pier2 x896-1016 crosses horizontal channel; north plateau y<143
#  - exit door_w x980-1020 y0
import sys,time,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,dead

def battlecheck():
    s=drv.st()
    return s.get('in_battle') or s.get('room_name')=='room_battle'
def pos():return drv.pos()
def roomchg():
    r=drv.st().get('room_name')
    return r not in ('room_water12','room_battle') and r is not None

def main():
    drv.attach()
    os.makedirs('runs/devin_swe1/map4',exist_ok=True)
    log('w12run start',pos())
    n=0;lastshot=0
    def shot():
        nonlocal n,lastshot
        p=pos()
        if p[0] is not None and time.time()-lastshot>2.0:
            n+=1;lastshot=time.time()
            try:drv.shot('runs/devin_swe1/map4/R_%d_%d_%03d.png'%(p[0],p[1],n))
            except Exception:pass
    def step(keys,sec):
        t0=time.time()
        while time.time()-t0<sec:
            if dead():return 'DEAD'
            if battlecheck():rlib.fleeif();continue
            st=drv.st()
            if st.get('dialogue') or st.get('choicer'):
                drv.tap('z',0.25);time.sleep(0.15);continue
            if roomchg():return 'EXIT'
            diag(keys,0.22);shot()
    def zone(p):
        x,y=p
        if x is None:return 'unknown'
        if x>880 and y<650:return 'strip'
        if y>=640 and x>=600:return 'bottomlane'
        if y>500:return 'lobearea'
        return 'island'
    def moveto(wx,wy,timeout=25,slip=0):
        twp=time.time()
        while time.time()-twp<timeout:
            if dead():log('DIED');return 'DEAD'
            if battlecheck():rlib.fleeif();continue
            if drv.st().get('dialogue') or drv.st().get('choicer'):
                drv.tap('z',0.25);time.sleep(0.15);continue
            if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 'EXIT'
            p=pos()
            if p[0] is None:time.sleep(0.2);continue
            x,y=p
            if abs(x-wx)<14 and abs(y-wy)<14:return 'OK'
            keys=[]
            if x<wx-5:keys.append('right')
            elif x>wx+5:keys.append('left')
            if y<wy-5:keys.append('down')
            elif y>wy+5:keys.append('up')
            if not keys:keys=['right']
            r=step(keys,0.4)
            if r:return r
        return 'TIMEOUT'
    tstart=time.time()
    northdone=False
    while time.time()-tstart<520:
        if dead():log('DIED');return 1
        if battlecheck():rlib.fleeif();continue
        if drv.st().get('dialogue') or drv.st().get('choicer'):
            drv.tap('z',0.25);time.sleep(0.15);continue
        if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
        p=pos()
        if p[0] is None:time.sleep(0.2);continue
        x,y=p
        z=zone(p)
        log('state',z,p)
        if y<143 and 880<x<1120:
            # already on north plateau (e.g. bounced back through door_w) - go straight out
            log('north plateau fast path',p)
            r=moveto(1013,60,timeout=15)
            if r=='EXIT':return 0
            if r=='DEAD':return 1
            step(['up'],2.5)
            if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
            continue
        if z=='strip':
            # peninsula x890-1010 y330-418 is a dead-end; only descent is west notch x917-920
            # down to y422 row, then east along row to strip x1076, then north to bank y263
            if x<1010 and 300<y<418:
                for wx,wy in [(920,366),(918,412),(960,422)]:
                    r=moveto(wx,wy,timeout=12)
                    if r=='EXIT':return 0
                    if r=='DEAD':return 1
            for wx,wy in [(1043,422),(1076,404),(1068,330),(1058,268)]:
                r=moveto(wx,wy,timeout=14)
                if r=='EXIT':return 0
                if r=='DEAD':return 1
            lanes=[1000,980,1010,950,920,940,960,900]
            crossed=False
            for lx in lanes:
                moveto(lx,265,timeout=10)
                step(['up'],2.2)
                pp=pos();shot()
                log('pierlane',lx,'at',pp)
                if pp[1] and pp[1]<200:
                    log('CHANNEL CROSSED at x',lx,pp);crossed=True;break
                if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
            if not crossed:
                log('pier lanes exhausted, rescanning')
                continue
            # north plateau: walk to door_w x980-1020,y0
            for tr in range(30):
                if battlecheck():rlib.fleeif();continue
                if drv.st().get('dialogue') or drv.st().get('choicer'):
                    drv.tap('z',0.25);time.sleep(0.15);continue
                if roomchg():log('ROOM CHANGED',drv.st().get('room_name'),pos());return 0
                pp=pos()
                if pp[0] is None:break
                xx,yy=pp
                if yy<30 and 970<xx<1030:
                    step(['up'],0.5)
                else:
                    r=moveto(1013,30,timeout=6)
                    if r in('EXIT','DEAD'):break
                if yy<20:break
            log('door_w push end',pos())
            return 0
        if z=='bottomlane':
            # east along lane to x1075 then north into strip
            if x<1070:
                r=step(['right'],0.45)
                if y<678:step(['right','down'],0.3)
                if r=='EXIT':return 0
                # unstick wiggle if needed handled by loop iteration variance
                continue
            else:
                # at second channel: go north into strip
                step(['right','up'],0.5)
                continue
        if z=='lobearea':
            # descend corridor / cross pier via waypoints
            seq=[(599,655),(700,605),(760,585),(830,575),(880,585),(905,650),(940,689)]
            for wx,wy in seq:
                r=moveto(wx,wy,timeout=18)
                if r=='EXIT':return 0
                if r=='DEAD':return 1
            continue
        # island: get to lobe entry x400,y465 and slide in
        r=moveto(400,462,timeout=20)
        if r=='EXIT':return 0
        if r=='DEAD':return 1
        step(['right','down'],1.2)
        # verify descending into lobe
        pp=pos()
        if pp[1] and pp[1]<495:
            # slide harder along the entry notch
            step(['down'],0.5);step(['right','down'],1.0);step(['right'],0.5)
    log('w12run end',pos())
    return 0
