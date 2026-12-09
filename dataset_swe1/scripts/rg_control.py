# Royal Guards pacifist controller: Clean Armor RG02 -> catch green armor -> Whisper RG01 -> Spare.
# Uses OS keys for menus/movement and CV only for bullet colors inside the vertical bullet box.
import sys,time,os,json,math
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav
from undertale_bench.ipc import _os_key,_focus_game
from undertale_bench.window import find_window,grab
import numpy as np, cv2

KEYS=['left','right','up','down']
LOGPATH='runs/devin_swe1/rg_control_log.jsonl'

def log(*a): print(*a,flush=True)
def key(k,sec=.09,pause=.22):
    _focus_game();_os_key(k,True);time.sleep(sec);_os_key(k,False);time.sleep(pause)
def tapz(wait=.45):
    _focus_game();_os_key('z',True);time.sleep(.07);_os_key('z',False);time.sleep(wait)
def release():
    for k in KEYS:_os_key(k,False)
def setkeys(want,held):
    want=set(want)
    for k in KEYS:
        if (k in want) != (k in held):
            _os_key(k,k in want)
            if k in want:held.add(k)
            else:held.discard(k)

def battle_state():
    return drv.st() or {}

def wait_soul(pred,timeout=8,label=''):
    t0=time.time()
    while time.time()-t0<timeout:
        s=battle_state();sx,sy=s.get('soul_x'),s.get('soul_y')
        if sx is not None and sy is not None and pred(sx,sy,s):return (sx,sy,s)
        if not s.get('in_battle'):return None
        time.sleep(.06)
    log('wait_soul timeout',label,battle_state())
    return None

def press_until_y(targety,timeout=3):
    t0=time.time()
    while time.time()-t0<timeout:
        s=battle_state();sx,sy=s.get('soul_x'),s.get('soul_y')
        if sy is None:return False
        if abs(sy-targety)<=2:return True
        key('down' if sy<targety else 'up',.07,.18)
    return False

def choose_act_target_act(target,act):
    """target 'rg01'/'rg02'; act 'clean'/'whisper'. Assumes main command menu."""
    t0=time.time()
    while time.time()-t0<5:
        s=battle_state();sx,sy=s.get('soul_x'),s.get('soul_y')
        if sx is None:return False
        if sy==446:
            if abs(sx-193)<=4:break
            key('right' if sx<193 else 'left',.07,.2)
        else:
            key('x',.07,.25)
    else:
        return False
    key('z',.07,.35)
    wanty=310 if target=='rg02' else 278
    if not wait_soul(lambda x,y,s: x==64 and y in (278,310),4,'targetmenu'):
        log('target menu not detected');return False
    press_until_y(wanty,3)
    key('z',.07,.35)
    if not wait_soul(lambda x,y,s: y in (278,310),4,'actmenu'):
        log('act menu not detected');return False
    if act=='clean':
        press_until_y(310,3)
        s=battle_state()
        if s.get('soul_x') not in (64,None) and s.get('soul_x')>100:key('left',.07,.18)
    elif act=='whisper':
        press_until_y(278,3)
        key('right',.07,.22)
    key('z',.07,.5)
    return True

class Tracker:
    def __init__(self):
        self.tracks=[];self.nextid=1
    def update(self,pts,dt):
        used=set();out=[]
        for tr in self.tracks:
            best=None;bd=999
            for i,p in enumerate(pts):
                if i in used:continue
                d=math.hypot(p[0]-tr['x'],p[1]-tr['y'])
                if d<bd:bd=d;best=i
            if best is not None and bd<42:
                p=pts[best];used.add(best)
                vx=(p[0]-tr['x'])/max(dt,.01);vy=(p[1]-tr['y'])/max(dt,.01)
                tr['vx']=0.55*vx+0.45*tr.get('vx',0);tr['vy']=0.55*vy+0.45*tr.get('vy',0)
                tr['x']=p[0];tr['y']=p[1];tr['area']=p[2];tr['age']=0;tr['seen']+=1
                out.append(tr)
            else:
                tr['age']+=dt
                if tr['age']<.22:out.append(tr)
        for i,p in enumerate(pts):
            if i not in used:
                tr={'id':self.nextid,'x':p[0],'y':p[1],'vx':0.0,'vy':0.0,'area':p[2],'age':0,'seen':1,'kind':p[3]}
                self.nextid+=1;out.append(tr)
        self.tracks=out
        return out

def detect(img):
    x0,y0,x1,y1=275,55,371,386
    crop=img[y0:y1,x0:x1]
    R,G,B=crop[:,:,0],crop[:,:,1],crop[:,:,2]
    gm=((R<90)&(G>170)&(B<90)).astype('uint8')
    wm=((R>235)&(G>235)&(B>235)).astype('uint8')
    greens=[];whites=[]
    for mask,arr in [(gm,greens),(wm,whites)]:
        n,lab,stats,cents=cv2.connectedComponentsWithStats(mask,8)
        for i in range(1,n):
            x,y,w,h,area=stats[i]
            cx,cy=cents[i]
            kind='green' if mask is gm else 'white'
            if kind=='green':
                # reject the thin background grid (huge sparse bbox); armor is compact and dense
                if area>=100 and 10<=w<=58 and 10<=h<=52 and area/float(max(1,w*h))>.22:
                    arr.append((cx+x0,cy+y0,area,kind,(x+x0,y+y0,w,h)))
            else:
                if 12<=area<=420 and w<=35 and h<=35:arr.append((cx+x0,cy+y0,area,kind,(x+x0,y+y0,w,h)))
    return greens,whites

def collect_wave(maxt=28):
    """Catch green armor while avoiding white stars. Returns (survived,touches,hp)."""
    log('collect_wave start')
    w=find_window();held=set();wt=Tracker();gt=Tracker();logf=open(LOGPATH,'a',buffering=1)
    t0=time.time();lastt=t0;lastz=t0;touches=0;lasttouch=-9;lastact=(0,0);nog=0
    try:
        while time.time()-t0<maxt:
            now=time.time();dt=min(.12,max(.015,now-lastt));lastt=now
            s=battle_state()
            if not s.get('in_battle'):return True,touches,s.get('hp') or 0
            hp=s.get('hp') or 0
            if hp<=0:return False,touches,hp
            sx,sy=s.get('soul_x'),s.get('soul_y')
            if sx is None or sy is None:time.sleep(.025);continue
            if sy>=420:
                log('wave end/menu hp',hp,'touches',touches)
                return True,touches,hp
            img=grab(w[1])
            greens,whites=detect(img)
            gtracks=gt.update(greens,dt);wtracks=wt.update(whites,dt)
            if not greens and not whites:
                nog+=dt
                if nog>.9 and now-lastz>1.1:
                    release();tapz(.15);lastz=now;nog=0
            else:nog=0
            target=None
            if gtracks:
                g=max(gtracks,key=lambda q:q['area'])
                target=(g['x'],g['y'],g.get('vx',0),g.get('vy',0))
            speed=92.0;steps=5;dtp=.085
            acts=[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,-1),(-1,1),(1,1),(0,0)]
            best=None
            for a in acts:
                px,py=sx,sy;cost=0.0;endg=999.0
                for stp in range(1,steps+1):
                    tt=stp*dtp
                    px=max(282,min(363,px+a[0]*speed*dtp))
                    py=max(62,min(378,py+a[1]*speed*dtp))
                    for b in wtracks:
                        bx=b['x']+b.get('vx',0)*tt*.75;by=b['y']+b.get('vy',0)*tt*.75
                        dx=(px-bx)/15.0;dy=(py-by)/15.0
                        dn=math.sqrt(dx*dx+dy*dy)
                        if dn<1.0:cost+=90/(dn+.12)
                        elif dn<2.2:cost+=7/(dn+.08)
                    if target:
                        gx=target[0]+target[2]*tt*.7;gy=target[1]+target[3]*tt*.7
                        endg=math.hypot(px-gx,py-gy)
                    cost+=0.008*abs(px-321)+0.002*abs(py-220)
                if target:
                    cost+=0.10*endg
                    if endg<16:cost-=28
                    elif endg<28:cost-=9
                else:
                    cost+=0.04*math.hypot(px-321,py-220)
                if a!=lastact:cost+=0.45
                if best is None or cost<best[0]:best=(cost,a)
            act=best[1];lastact=act
            keys=[]
            if act[0]<0:keys.append('left')
            elif act[0]>0:keys.append('right')
            if act[1]<0:keys.append('up')
            elif act[1]>0:keys.append('down')
            setkeys(keys,held)
            if target:
                d=math.hypot(sx-target[0],sy-target[1])
                if d<22 and now-lasttouch>.55:
                    touches+=1;lasttouch=now;log('GREEN TOUCH',touches,'hp',hp,'t',round(now-t0,2))
            rec={'t':round(now-t0,2),'hp':hp,'sx':sx,'sy':sy,'act':act,'touch':touches,
                 'g':[(round(q['x'],1),round(q['y'],1),round(q.get('vx',0),1),round(q.get('vy',0),1),int(q['area'])) for q in gtracks],
                 'w':[(round(q['x'],1),round(q['y'],1),round(q.get('vx',0),1),round(q.get('vy',0),1),int(q['area'])) for q in wtracks]}
            logf.write(json.dumps(rec)+'\n')
            time.sleep(.018)
    finally:
        release()
    return (battle_state().get('hp') or 0)>0,touches,battle_state().get('hp') or 0


def dodge_wave(maxt=28):
    """Survive a wave while ignoring green objectives."""
    log('dodge_wave start')
    w=find_window();held=set();wt=Tracker();logf=open(LOGPATH,'a',buffering=1)
    t0=time.time();lastt=t0;lastact=(0,0);nog=0;lastz=t0
    try:
        while time.time()-t0<maxt:
            now=time.time();dt=min(.12,max(.015,now-lastt));lastt=now
            s=battle_state()
            if not s.get('in_battle'):return True,s.get('hp') or 0
            hp=s.get('hp') or 0
            if hp<=0:return False,hp
            sx,sy=s.get('soul_x'),s.get('soul_y')
            if sx is None or sy is None:time.sleep(.025);continue
            if sy>=420:
                log('dodge wave end/menu hp',hp)
                return True,hp
            img=grab(w[1])
            greens,whites=detect(img)
            wtracks=wt.update(whites,dt)
            if not greens and not whites:
                nog+=dt
                if nog>.9 and now-lastz>1.1:
                    release();tapz(.15);lastz=now;nog=0
            else:nog=0
            speed=92.0;steps=7;dtp=.075
            acts=[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,-1),(-1,1),(1,1),(0,0)]
            best=None
            for a in acts:
                px,py=sx,sy;cost=0.0
                for stp in range(1,steps+1):
                    tt=stp*dtp
                    px=max(282,min(363,px+a[0]*speed*dtp))
                    py=max(62,min(378,py+a[1]*speed*dtp))
                    for b in wtracks:
                        bx=b['x']+b.get('vx',0)*tt*.9;by=b['y']+b.get('vy',0)*tt*.9
                        dx=(px-bx)/14.0;dy=(py-by)/14.0
                        dn=math.sqrt(dx*dx+dy*dy)
                        if dn<1.25:cost+=130/(dn+.10)
                        elif dn<2.6:cost+=9/(dn+.08)
                    cost+=0.012*abs(px-321)+0.004*abs(py-220)
                if a!=lastact:cost+=0.35
                if best is None or cost<best[0]:best=(cost,a)
            act=best[1];lastact=act
            keys=[]
            if act[0]<0:keys.append('left')
            elif act[0]>0:keys.append('right')
            if act[1]<0:keys.append('up')
            elif act[1]>0:keys.append('down')
            setkeys(keys,held)
            rec={'t':round(now-t0,2),'hp':hp,'sx':sx,'sy':sy,'act':act,'touch':'dodge','g':[],
                 'w':[(round(q['x'],1),round(q['y'],1),round(q.get('vx',0),1),round(q.get('vy',0),1),int(q['area'])) for q in wtracks]}
            logf.write(json.dumps(rec)+'\n')
            time.sleep(.016)
    finally:
        release()
    return (battle_state().get('hp') or 0)>0,battle_state().get('hp') or 0


def advance_to_wave(timeout=10):
    t0=time.time()
    while time.time()-t0<timeout:
        s=battle_state();sx,sy=s.get('soul_x'),s.get('soul_y')
        if sx is not None and sx>250 and sy is not None and 50<sy<400:return True
        if sy==446:return False
        tapz(.35)
    return False

def main():
    hotnav.attach();_focus_game();release()
    s=battle_state();log('start', {k:s.get(k) for k in ['room','room_name','hp','plot','soul_x','soul_y','in_battle','battlegroup']})
    if not s.get('in_battle'):
        log('not in battle');return 2
    if s.get('soul_y')==446:
        ok=choose_act_target_act('rg02','clean')
        log('clean select ok',ok,'state',{k:battle_state().get(k) for k in ['soul_x','soul_y','hp','myfight']})
    if advance_to_wave():
        ok,t,hp=collect_wave()
        log('collect result',ok,'touches',t,'hp',hp,'state',{k:battle_state().get(k) for k in ['soul_x','soul_y','hp','myfight','in_battle']})
        hotnav.shot('runs/devin_swe1/rg_after_collect.png')
    else:
        log('no wave detected')
    return 0
if __name__=='__main__':sys.exit(main())
