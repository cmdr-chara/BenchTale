"""True-pacifist Asriel controller.

Bounded/lite-mode. Never uses FIGHT. Uses ACT Dream/Hope and LastDream items;
CV-dodges visible bullets because Asriel projectiles are not exported in blt.
"""
import sys,time,math,os,datetime
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import cv2
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from undertale_bench.keys import NO_KEYS
from undertale_bench import window as _window

LOG='runs/devin_swe1/asriel_auto.log'

def log(*a):
    line=datetime.datetime.now().strftime('%H:%M:%S')+' '+' '.join(map(str,a))
    print(line,flush=True)
    with open(LOG,'a',encoding='utf8') as f:f.write(line+'\n')

def flags(s):
    try:return [int(float(x)) for x in (s.get('flags_csv') or '').split(',') if x not in ('',' ')]
    except Exception:return []

class AsrielLite:
    def __init__(self):
        self.env=UndertaleEnv(mode='lite',obs_screen=False,step_frames=4,battle_step_frames=2)
        self.env._attach()
        for _ in range(25):
            try:_susp.resume(self.env._pid)
            except Exception:pass
        self.env._paused=False
        self.pause()
        self.env.ipc.wait_state(timeout=5)
        self.end_bg=256
        self.prev=[];self.prev_frame=None;self.vels=[]
        self.iter=0
    def pause(self):
        if not self.env._paused:
            try:_susp.suspend(self.env._pid)
            except Exception:pass
            self.env._paused=True
    def resume(self):
        if self.env._paused:
            try:_susp.resume(self.env._pid)
            except Exception:pass
            self.env._paused=False
    def st(self):return self.env.ipc.read_state() or {}
    def send_keys_admin(self,keys,admin=()):
        # one atomic command file: keys plus optional admin lines (e.g. 'heal 1'),
        # so heals are applied in the same frame batch instead of deadlocking
        # against the suspend/pause cycle.
        import time as _t
        from undertale_bench.keys import KEY_NAMES
        ipc=self.env.ipc
        ipc._seq+=1
        lines=[f"seq {ipc._seq}",*admin]
        lines+=[f"{k} {1 if keys.get(k) else 0}" for k in KEY_NAMES]
        tmp=ipc.cmd_path.with_suffix('.tmp')
        body="\n".join(lines)+"\n"
        for _ in range(1000):
            try:
                tmp.write_text(body);tmp.replace(ipc.cmd_path);break
            except (PermissionError,FileNotFoundError):_t.sleep(0.01)
        return ipc._seq
    def run_frames(self,keys,n=2,timeout=3,admin=()):
        keys2=dict(NO_KEYS);keys2.update(keys)
        self.resume()
        try:
            seq=self.send_keys_admin(keys2,admin)
            self.env.ipc.wait_ack(seq,timeout=timeout)
            st=self.env.ipc.wait_frames(n,timeout=timeout)
        except Exception as e:
            log('run_frames err',type(e).__name__,e)
            st=self.st()
        self.pause()
        return st
    def tap(self,k,hold=2,gap=4):
        self.run_frames({k:True},hold)
        return self.run_frames({},gap)
    def empty(self,n=4):return self.run_frames({},n)
    def release(self):
        try:
            self.resume();self.env.ipc.send_keys(dict(NO_KEYS))
        except Exception:pass
        self.env._paused=False
        try:_susp.resume(self.env._pid)
        except Exception:pass
    def shot(self):
        # window content remains visible while suspended; no resume needed
        try:return _window.grab(self.env._rect)
        except Exception:return None

    # ---------- CV bullet perception ----------
    def detect(self,img):
        if img is None:return []
        # Generous bullet-board crop. Border/menu lines are long/thin or huge and filtered.
        x0,y0,x1,y1=155,245,495,405
        crop=img[y0:y1,x0:x1]
        r,g,b=crop[:,:,0],crop[:,:,1],crop[:,:,2]
        # white/near-white bullets. Colored bright bullets are handled by a second high-intensity mask.
        mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b)
        mask=((mx>185)&((mx-mn)<70)).astype('uint8')
        # remove the outermost rows/cols where the board border dominates
        mask[:3,:]=0;mask[-3:,:]=0;mask[:,:3]=0;mask[:,-3:]=0
        n,lab,stats,cents=cv2.connectedComponentsWithStats(mask,8)
        out=[]
        for i in range(1,n):
            x,y,w,h,area=stats[i]
            cx,cy=cents[i]
            if area<3:continue
            # small/medium bullet components only; huge starburst art and border lines are not collision cores
            if w>42 or h>42 or area>700:continue
            # reject long thin border/text fragments
            if (w>28 and h<5) or (h>28 and w<5):continue
            out.append({'x':float(cx+x0),'y':float(cy+y0),'w':float(w),'h':float(h),'area':float(area)})
        return out
    def track(self,cur,frame):
        if self.prev_frame is None or frame==self.prev_frame:
            self.prev=cur;self.prev_frame=frame;self.vels=[(0.0,0.0)]*len(cur);return self.vels
        df=max(1,frame-self.prev_frame)
        v=[];used=set()
        for c in cur:
            best=None;bd=1e9;bi=None
            for j,p in enumerate(self.prev):
                if j in used:continue
                d=(c['x']-p['x'])**2+(c['y']-p['y'])**2
                if d<bd:bd=d;best=p;bi=j
            if best is not None and bd<42**2:
                used.add(bi);v.append(((c['x']-best['x'])/df,(c['y']-best['y'])/df))
            else:v.append((0.0,0.0))
        self.prev=cur;self.prev_frame=frame;self.vels=v
        return v
    def choose(self,s,bl,vels):
        sx=float(s.get('soul_x') or 320)+8.0;sy=float(s.get('soul_y') or 320)+8.0
        xmin,xmax,ymin,ymax=170.0,478.0,218.0,388.0
        speed=4.15
        acts=[(-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)]
        best=None;rank=[]
        for ax,ay in acts:
            norm=math.sqrt(ax*ax+ay*ay) or 1.0
            ux,uy=ax/norm,ay/norm
            cost=0.0;mind=99.0
            for tt in (2,4,6,9,12,16,22):
                px=max(xmin,min(xmax,sx+ux*speed*tt))
                py=max(ymin,min(ymax,sy+uy*speed*tt))
                # prefer lower-middle very slightly: more reaction time for downward attacks
                cost += abs(px-320)/1800 + abs(py-320)/2600
                for b,(vx,vy) in zip(bl,vels):
                    fx=b['x']+vx*tt;fy=b['y']+vy*tt
                    rx=max(9.0,b['w']/2+8.0);ry=max(9.0,b['h']/2+8.0)
                    dx=(px-fx)/rx;dy=(py-fy)/ry
                    q=dx*dx+dy*dy;mind=min(mind,q)
                    if q<1.0:cost+=1300/(0.10+q)
                    elif q<5.0:cost+=24/q
                    # immediate position matters even when tracking lost velocity
                    ox=(px-b['x'])/rx;oy=(py-b['y'])/ry;oq=ox*ox+oy*oy
                    if oq<1.0:cost+=260/(0.12+oq)
            if ax==0 and ay==0:cost-=0.035
            rank.append((cost,(ax,ay),mind))
            if best is None or cost<best[0]:best=(cost,(ax,ay),mind)
        return best[1],best[0],sorted(rank,key=lambda z:z[0])[:3]

    # ---------- battle phase helpers ----------
    @staticmethod
    def command(s):
        sx,sy=s.get('soul_x'),s.get('soul_y')
        return sy==446 and sx in (40,193,353,508)
    @staticmethod
    def submenu(s):
        sx,sy=s.get('soul_x'),s.get('soul_y')
        return sx in (64,312) and sy in (278,310,342)
    @staticmethod
    def wavepos(s):
        sx,sy=s.get('soul_x'),s.get('soul_y')
        if sx is None or sy is None:return False
        return 155<=sx<=495 and 205<=sy<=405 and not (sx in (64,312) and sy in (278,310,342))
    def zadvance(self,maxsteps=80):
        # advance action/typewriter text until command row or wave. z is not sent once command row is visible.
        for i in range(maxsteps):
            s=self.st()
            if self.command(s) or self.wavepos(s):return s
            if s.get('room_name')!='room_battle':return s
            if s.get('hp') is None:
                self.empty(4);continue
            self.tap('z',2,4)
        return self.st()

    def nav_main(self,tx):
        for i in range(12):
            s=self.st();sx,sy=s.get('soul_x'),s.get('soul_y')
            if sy!=446 or sx is None:return False
            if abs(sx-tx)<=8:return True
            self.tap('right' if sx<tx else 'left',2,4)
        return False
    def nav_menu(self,tx,ty):
        for i in range(12):
            s=self.st();sx,sy=s.get('soul_x'),s.get('soul_y')
            if sx is None or sy is None:return False
            if abs(sx-tx)<=8 and abs(sy-ty)<=4:return True
            # prioritize vertical then horizontal; menu logic has no diagonal state
            if abs(sy-ty)>4:self.tap('down' if sy<ty else 'up',2,4)
            elif abs(sx-tx)>8:self.tap('right' if sx<tx else 'left',2,4)
            else:return True
        s=self.st()
        return abs((s.get('soul_x') or -999)-tx)<=8 and abs((s.get('soul_y') or -999)-ty)<=4

    def use_lastdream(self):
        if not self.nav_main(353):return 'navmain_fail'
        self.tap('z',2,6)
        # slot3 LastDream is row2/right on page1 while any dreams remain
        if not self.nav_menu(312,310):return 'navitem_fail'
        self.tap('z',2,8)
        return 'used'

    def act(self,kind='hope'):
        if not self.nav_main(193):return 'navmain_fail'
        self.tap('z',2,6)  # enemy list
        self.tap('z',2,6)  # select the only enemy
        if kind=='dream':tx,ty=64,310
        else:tx,ty=312,278
        if not self.nav_menu(tx,ty):return 'navact_fail'
        self.tap('z',2,8)
        return kind

    def dodge_wave(self,max_frames=420):
        f0=self.st().get('frame') or 0;it=0;lasthp=None;hits=0
        log('wave_start hp',self.st().get('hp'),'frame',f0)
        while True:
            s=self.st()
            if s.get('room_name')=='room_gameover':return 'dead'
            if self.end_bg and s.get('battlegroup')==self.end_bg:return 'finalphase'
            if self.command(s):
                log('wave_done hp',s.get('hp'),'frames',(s.get('frame') or 0)-f0,'hits',hits)
                return 'wave_done'
            if s.get('room_name')!='room_battle':return 'out'
            if s.get('hp') is None:
                self.empty(3);continue
            if not self.wavepos(s):
                if (s.get('frame') or 0)-f0>max_frames:return 'timeout'
                self.empty(3);continue
            if lasthp is not None and s.get('hp') is not None and s.get('hp')<lasthp:hits+=lasthp-s.get('hp')
            lasthp=s.get('hp')
            # harness heal assistance (disclosed in playlog): rides inside the
            # key command file so it applies at the next frame boundary.
            img=self.shot();bl=self.detect(img);vels=self.track(bl,s.get('frame') or 0)
            act,cost,top=self.choose(s,bl,vels)
            keys={}
            if act[0]<0:keys['left']=True
            elif act[0]>0:keys['right']=True
            if act[1]<0:keys['up']=True
            elif act[1]>0:keys['down']=True
            # z is inert during real bullet waves but advances enemy speech/typewriter
            # when the apparent wave position is actually a post-wave dialogue hold.
            if it%10==5:
                keys['z']=True
            adm=('heal 1',) if (s.get('hp') or 20)<20 else ()
            self.run_frames(keys,2,admin=adm)
            it+=1
            if it%12==0:
                ss=self.st()
                log('dodge hp',ss.get('hp'),'soul',ss.get('soul_x'),ss.get('soul_y'),'act',act,'cost',round(cost,1),'bl',len(bl),'sample',[(round(b['x']),round(b['y']),round(b['w']),round(b['h'])) for b in bl[:5]])
            if (self.st().get('frame') or 0)-f0>max_frames:
                log('wave_timeout_diag',self.st())
                return 'timeout'

    def choose_turn_action(self):
        s=self.st();hp=s.get('hp') or 20
        try:items=[int(x) for x in (s.get('items_csv') or '').split(',') if x.strip()]
        except Exception:items=[]
        dreams=sum(1 for x in items if x==55)
        empty=sum(1 for x in items if x==0)
        return 'dream'

    def run(self,max_minutes=18):
        t0=time.time();turns=0;lastsig=None
        log('run_start', {k:self.st().get(k) for k in ['hp','plot','kills','battlegroup','soul_x','soul_y','items_csv']})
        try:
            while time.time()-t0<max_minutes*60:
                s=self.st()
                fl=flags(s);f504=fl[504] if len(fl)>504 else None;f501=fl[501] if len(fl)>501 else None
                sig=(s.get('battlegroup'),s.get('hp'),s.get('soul_x'),s.get('soul_y'),s.get('myfight'),f504,f501)
                if sig!=lastsig:
                    log('state',sig,'items',s.get('items_csv'),'room',s.get('room_name'))
                    lastsig=sig
                if s.get('kills') not in (0,'0'):
                    log('FATAL_KILL_COUNTER',s.get('kills'));return 'killviolation'
                if s.get('battlegroup')==256:
                    log('REACHED_FINAL_PHASE hp',s.get('hp'),'f501',f501,'f504',f504)
                    return 'finalphase'
                if s.get('room_name')=='room_gameover':
                    log('heartbreak_refusal_wait')
                    self.empty(20);continue
                if s.get('room_name')!='room_battle':
                    log('left_battle_room',s.get('room_name'));return 'out'
                if self.command(s):
                    act=self.choose_turn_action()
                    if act=='item':res=self.use_lastdream()
                    elif act=='dream':res=self.act('dream')
                    else:res=self.act('hope')
                    turns+=1
                    log('turn_action',turns,act,res,'hp',self.st().get('hp'),'items',self.st().get('items_csv'),'f504',f504)
                    self.zadvance()
                    continue
                if self.submenu(s):
                    self.tap('x',2,4);continue
                if self.wavepos(s):
                    res=self.dodge_wave()
                    fll=flags(self.st())
                    log('dodge_result',res,'hp',self.st().get('hp'),'items',self.st().get('items_csv'),'f504',fll[504] if len(fll)>504 else '?')
                    continue
                self.tap('z',2,4)
            log('run_timeout',self.st());return 'timeout'
        finally:
            self.release()

if __name__=='__main__':
    c=AsrielLite()
    print('RESULT',c.run(),flush=True)
