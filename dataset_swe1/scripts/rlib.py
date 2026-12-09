# shared robust driver library: nav + flee + heal + gameover recovery
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key

def log(*a):print(*a,flush=True)
def dead():return drv.st().get('room_name')=='room_gameover'
def ib():return drv.ib()

def fleeif():
    if drv.ib():
        log('battle @',drv.pos(),'hp',drv.st().get('hp'))
        flee2()
        log('fled, hp',drv.st().get('hp'))

def recover_gameover():
    for i in range(40):
        if not dead():return True
        drv.tap('z',0.25);time.sleep(0.8)
    return not dead()

def heal_if_needed(threshold=20):
    """Eat a cinnamon bun when hurt. Verified menu sequence in heal.py."""
    s=drv.st()
    hp=s.get('hp');mh=s.get('maxhp') or 20
    if hp is None or hp>=min(mh,threshold):return False
    if s.get('in_battle') or s.get('dialogue') or dead():return False
    items=s.get('items_csv') or ''
    if '21' not in items and '19' not in items:return False
    import heal
    log('healing hp%d/%d'%(hp,mh))
    before=hp
    ok=heal.eat_healitem(logf=log)
    hp2=drv.st().get('hp')
    log('post-heal hp',hp2)
    return ok

def diag(keys,sec):
    for k in keys:_os_key(k,True)
    time.sleep(sec)
    for k in keys:_os_key(k,False)
    time.sleep(0.06)

def nav(tx,ty,tol=3,timeout=30,heal=True):
    t0=time.time();last=None;stuck=0;jt=0
    while time.time()-t0<timeout:
        if dead():return None
        fleeif()
        if heal:heal_if_needed()
        s=drv.st()
        if s.get('dialogue') or s.get('choicer'):drv.tap('z',0.3);time.sleep(0.3);continue
        p=drv.pos()
        if p[0] is None:time.sleep(0.15);continue
        x,y=p
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return p
        keys=[]
        if x<tx-tol:keys.append('right')
        elif x>tx+tol:keys.append('left')
        if y<ty-tol:keys.append('down')
        elif y>ty+tol:keys.append('up')
        if not keys:return p
        diag(keys,0.22)
        p2=drv.pos()
        if p2==p:
            stuck+=1
            if stuck>=3:
                jt+=1
                perp=(['down','up'][jt%2]) if keys[0] in ('left','right') else (['right','left'][jt%2])
                diag([keys[0],perp] if len(keys)==1 else keys,0.15)
                if stuck>=8:
                    diag([perp],0.2);stuck=0
        else:stuck=0
    return drv.pos()

def way(points,tol=3,timeout=30):
    for p in points:
        r=nav(p[0],p[1],tol=tol,timeout=timeout)
        if r is None or abs(r[0]-p[0])>10 or abs(r[1]-p[1])>10:
            log('waypoint miss',p,'got',r);return False
    return True

def flee2(maxt=90):
    """Flee with bullet dodging during enemy waves. Returns when out of battle."""
    t0=time.time();last=None;sc2=0;blogn=0
    while time.time()-t0<maxt:
        s=drv.st()
        if not s.get('in_battle'):return True
        if dead():return False
        sx,sy=s.get('soul_x'),s.get('soul_y')
        bl=s.get('blt') or []
        blogn+=1
        if blogn%6==0:
            try:
                with open('runs/devin_swe1/battlelog.txt','a') as fh:
                    fh.write('hp%s soul %s,%s blt%d mf%s\n'%(s.get('hp'),sx,sy,len(bl),s.get('myfight')))
            except Exception:pass
        if sx is None or sy is None:
            time.sleep(0.2);continue
        in_box=(200<=sx<=430 and 190<=sy<=410)
        if in_box:
            # enemy wave: dodge - move away from nearby bullets
            threats=[(bx,by) for bx,by in bl if (bx-sx)**2+(by-sy)**2<80**2]
            keys=[]
            if threats:
                rx=ry=0.0
                for bx,by in threats:
                    dx,dy=sx-bx,sy-by
                    d2=dx*dx+dy*dy+1.0
                    rx+=dx/d2;ry+=dy/d2
                if rx>0.00001 and sx<380:keys.append('right')
                elif rx<-0.00001 and sx>250:keys.append('left')
                if ry>0.00001 and sy<395:keys.append('down')
                elif ry<-0.00001 and sy>225:keys.append('up')
            if keys:
                diag(keys,0.12)
            else:
                time.sleep(0.08)
            continue
        # menu navigation (soul at y>=420 row or x508 mercy positions)
        cur=(sx,sy)
        if cur==last:sc2+=1
        else:sc2=0
        last=cur
        if sy==446:
            hp=s.get('hp') or 20
            items=s.get('items_csv') or ''
            if sx in (40,193,353):drv.tap('right')
            elif sx==508:
                drv.tap('z');time.sleep(0.7);drv.tap('down');time.sleep(0.2);drv.tap('z');time.sleep(1.3)
        elif sx==64 and sy<400:
            if sc2>5:drv.tap('x');time.sleep(0.3)
            elif sy==310:drv.tap('z');time.sleep(1.3)
            else:drv.tap('down')
        else:
            drv.tap('z',0.12)
    return not drv.st().get('in_battle')


def in_spearseg(s):
    """Undyne overworld spear volley: soul-mode active but not a battle."""
    return (not s.get('in_battle')) and s.get('soul_x') is not None and s.get('px') is None and s.get('room_name') not in (None,'room_gameover')

def spear_dodge(maxt=25):
    """Dodge a spear volley segment. Uses blt telemetry; horizontal evasion priority."""
    t0=time.time();logged=0
    while time.time()-t0<maxt:
        s=drv.st()
        if dead():return False
        if not in_spearseg(s):
            if time.time()-t0>0.8:return True
            time.sleep(0.1);continue
        sx,sy=s.get('soul_x'),s.get('soul_y')
        bl=s.get('blt') or []
        logged+=1
        if logged%2==0:
            try:
                with open('runs/devin_swe1/battlelog.txt','a') as fh:
                    fh.write(('SPEAR hp%s soul %s,%s blt%d %s room%s frame%s' % (s.get('hp'),sx,sy,len(bl),bl[:8],s.get('room_name'),s.get('frame'))) + chr(10))
            except Exception:pass
            try:
                if logged%10==0:drv.shot('runs/devin_swe1/spear_%d.png'%int((time.time()*10)%100000))
            except Exception:pass
        if sx is None:time.sleep(0.08);continue
        threats=[(bx+10.0,by) for bx,by in bl if isinstance(bx,(int,float))]
        keys=[]
        if threats:
            rx=ry=0.0
            for bx,by in threats:
                dx,dy=sx-bx,sy-by
                d2=dx*dx+dy*dy+1.0
                w=1.0/d2
                rx+=dx*w;ry+=dy*w
            if rx>0.0000001 and sx<385:keys.append('right')
            elif rx<-0.0000001 and sx>250:keys.append('left')
            if ry>0.0000001 and sy<380:keys.append('down')
            elif ry<-0.0000001 and sy>250:keys.append('up')
        if keys:diag(keys,0.09)
        else:time.sleep(0.05)
    return not dead()


def fastbattle_heart_pos():
    """Computer-vision locate the red soul in room_fastbattle.

    The harness does not expose soul_x/soul_y in this special room, but the
    heart is the only saturated red object inside the bullet-board crop. Return
    window-relative coordinates matching the approximate blt coordinate frame.
    """
    try:
        import win32gui
        from PIL import ImageGrab
        hs=[]
        def cb(h,extra):
            if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h)=='UNDERTALE':hs.append(h)
        win32gui.EnumWindows(cb,None)
        if not hs:return None
        l,t,r,b=win32gui.GetWindowRect(hs[0])
        # bullet board region in the 646x509 outer window; excludes HP bar.
        x0,y0,x1,y1=l+220,t+250,l+430,t+412
        im=ImageGrab.grab(bbox=(x0,y0,x1,y1)).convert('RGB')
        import numpy as np
        a=np.asarray(im)
        mask=(a[:,:,0]>150)&(a[:,:,1]<95)&(a[:,:,2]<95)
        ys,xs=np.nonzero(mask)
        if len(xs)<20:return None
        return (220+float(xs.mean()),250+float(ys.mean()),int(len(xs)))
    except Exception:
        return None

def fastbattle_dodge_cv(maxt=9):
    """Dodge Undyne's fastbattle spear rain using CV heart position + blt columns.

    Continuous-key version: the soul is too slow if arrows are pulsed with
    capture/processing gaps, so hold the current direction between decisions.
    """
    t0=time.time();lastlog=0;held=set()
    def setheld(keys):
        want=set(keys)
        for k in list(held-want):
            try:_os_key(k,False)
            except Exception:pass
            held.discard(k)
        for k in list(want-held):
            try:_os_key(k,True)
            except Exception:pass
            held.add(k)
    try:
        while time.time()-t0<maxt:
            s=drv.st()
            if dead():return False
            if s.get('room_name')!='room_fastbattle':return True
            bl=s.get('blt') or []
            hp=fastbattle_heart_pos()
            if hp:
                hx,hys,nred=hp
                hy=hys-90.0
                threats=[]
                for bx,by in bl:
                    if isinstance(bx,(int,float)) and isinstance(by,(int,float)) and by<hy+62 and by>hy-155:
                        threats.append((bx+10.0,by))
                if not threats:
                    threats=[(bx+10.0,by) for bx,by in bl if isinstance(bx,(int,float))]
                # Sequence-MPC dodge. Fastbattle spears keep nearly constant x
                # while falling at ~180 internal px/s. Search short left/stay/right
                # sequences instead of assuming one key is held for the whole
                # horizon; the older one-action MPC overshot narrow gaps and then
                # froze in the middle. Execute only the first input, receding-horizon.
                import itertools
                actions=[(-1,0),(1,0),(0,0)]
                bestact=(0,0);bestscore=-999;bestx=hx;bestcost=0
                dt=0.07;nstep=5;vy=250.0
                for seq in itertools.product((-1,0,1),repeat=nstep):
                    px=hx;mind=999.0
                    for step,a in enumerate(seq,1):
                        px=max(252.0,min(398.0,px+a*82.0*dt))
                        tt=step*dt
                        for bx,by in threats:
                            yy=by+vy*tt
                            dx=(px-bx)/15.0;dy=(hy-yy)/20.0
                            dd=(dx*dx+dy*dy)**0.5
                            if dd<mind:mind=dd
                    endx=px
                    score=mind-abs(endx-324)*0.0015
                    if score>bestscore:
                        bestscore=score;bestact=(seq[0],0);bestx=endx;bestcost=mind
                keys=[]
                ax,ay=bestact
                if ax<0:keys.append('left')
                elif ax>0:keys.append('right')
                # Vertical position is strategic rather than evasive: spears fall
                # downward, so the lower board gives ~0.2s more reaction time.
                # Drift downward only while the MPC says the immediate lane is safe;
                # never use vertical motion to dodge an incoming spear itself.
                if hy<298:
                    # Downward drift is useful even under mild threat: the spears
                    # are above and falling, so moving down reduces closure speed
                    # and buys horizontal repositioning time. Avoid combining it
                    # with an emergency horizontal correction unless the lane is
                    # at least moderately safe.
                    if not any(k in keys for k in ('left','right')) or bestcost>0.9:keys.append('down')
                elif hy>310:keys.append('up')
                try:
                    with open('runs/devin_swe1/cvspearlog.txt','a') as fh:
                        fh.write(repr((round(time.time(),3),s.get('hp'),round(hx,2),round(hys,2),bl,bestx,keys,round(bestcost,2)))+chr(10))
                except Exception:pass
                if time.time()-lastlog>0.35:
                    log('CVSPEAR hp',s.get('hp'),'heart',round(hx,1),round(hys,1),'best',bestx,'blt',bl[:6],'keys',keys)
                    lastlog=time.time()
                setheld(keys)
            else:
                setheld([])
            time.sleep(0.018)
    finally:
        setheld([])
    return not dead()


def fastbattle_dodge_gap(maxt=9):
    """Analytic column-gap dodge for Undyne's fastbattle spear rain.

    Spears fall in fixed columns at constant speed. For each candidate soul x,
    compute the worst horizontal margin at the moment each spear crosses the
    soul's height, assuming direct horizontal travel. Move toward the best x.
    """
    t0=time.time();held=set()
    def setheld(keys):
        want=set(keys)
        for k in list(held-want):
            try:_os_key(k,False)
            except Exception:pass
            held.discard(k)
        for k in list(want-held):
            try:_os_key(k,True)
            except Exception:pass
            held.add(k)
    try:
        while time.time()-t0<maxt:
            s=drv.st()
            if dead():return False
            if s.get('room_name')!='room_fastbattle':return True
            bl=s.get('blt') or []
            hppos=fastbattle_heart_pos()
            if not hppos:
                time.sleep(0.03);continue
            hx,hys,nred=hppos
            hy=hys-90.0
            vy=250.0;speed=160.0
            threats=[(bx+10.0,by) for bx,by in bl if isinstance(bx,(int,float)) and isinstance(by,(int,float))]
            tele_n=getattr(fastbattle_dodge_gap,'_tn',0)+1
            fastbattle_dodge_gap._tn=tele_n
            if tele_n%5==0:
                try:
                    with open('runs/devin_swe1/dodgetele.txt','a') as fh:
                        fh.write(('t%.2f hp%s hx%.1f hy%.1f blt%s'%(time.time()-t0,s.get('hp'),hx,hy,[(round(bx,1),round(by,1)) for bx,by in threats[:8]]))+chr(10))
                except Exception:pass
            bestscore=-999.0;bestcx=hx
            for cx in range(252,399,3):
                trx=abs(cx-hx)/speed
                worst=999.0
                for bx,by in threats:
                    ts=(hy-by)/vy
                    if ts<-0.05:
                        continue
                    if ts<0:ts=0.0
                    # soul x at crossing time ts, moving directly toward cx
                    if trx<1e-6:
                        xx=cx
                    else:
                        r=min(1.0,ts/trx)
                        xx=hx+(cx-hx)*r
                    dx=abs(xx-bx)
                    # vertical closeness amplifies danger when spear is near soul height NOW
                    dy=(hy-(by+vy*min(ts,trx)))/24.0
                    m=(dx-23.0)/16.0
                    if m<worst:worst=m
                # mild center preference to keep options open
                sc=worst-abs(cx-324)*0.002
                if sc>bestscore:
                    bestscore=sc;bestcx=cx
            keys=[]
            if bestcx<hx-4:keys.append('left')
            elif bestcx>hx+4:keys.append('right')
            # drift downward for reaction time when not in emergency
            if hy<285 and bestscore>0.2:keys.append('down')
            elif hy>300:keys.append('up')
            setheld(keys)
            time.sleep(0.015)
    finally:
        setheld([])
    return not dead()
