"""Lite-mode generic pacifist random-battle escape controller.

Uses the harness pause seam for fair reaction time. All loops are bounded and
the game is resumed/keys released on exit. Direct bridge input is deliberate:
OS arrow injection is focus-flaky, while bridge input reaches battle menus.
"""
import sys,time,math,os
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from undertale_bench.keys import NO_KEYS

LOG='runs/devin_swe1/litebattle_log.txt'

def _log(*a):
    print(*a,flush=True)
    try:
        with open(LOG,'a',encoding='utf8') as f:f.write('%.2f '%time.time()+ ' '.join(map(str,a))+'\n')
    except Exception:pass

class LiteBattle:
    def __init__(self,obs_screen=False):
        self.env=UndertaleEnv(mode='lite',obs_screen=obs_screen,step_frames=4,battle_step_frames=2)
        self.env._attach()
        for _ in range(25):
            try:_susp.resume(self.env._pid)
            except Exception:pass
        self.env._paused=False
        self.pause()
        self.env.ipc.wait_state(timeout=5)
        self.prev_blt=None;self.prev_frame=None;self.vels=[]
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
    def run_frames(self,keys,n=2,timeout=3):
        keys2=dict(NO_KEYS);keys2.update(keys)
        self.resume()
        try:
            seq=self.env.ipc.send_keys(keys2)
            self.env.ipc.wait_ack(seq,timeout=timeout)
            st=self.env.ipc.wait_frames(n,timeout=timeout)
        except Exception as e:
            _log('run_frames err',type(e).__name__,e)
            st=self.st()
        self.pause()
        return st
    def tap(self,k,hold=2,gap=3):
        self.run_frames({k:True},hold)
        return self.run_frames({},gap)
    def empty(self,n=3):return self.run_frames({},n)
    def release_and_resume(self):
        try:
            self.resume();self.env.ipc.send_keys(dict(NO_KEYS))
        except Exception:pass
        self.env._paused=False
        try:_susp.resume(self.env._pid)
        except Exception:pass

    @staticmethod
    def in_wave(s):
        sx,sy=s.get('soul_x'),s.get('soul_y')
        return sx is not None and sy is not None and 160<=sx<=490 and 210<=sy<=400

    def estimate_velocities(self,bl,frame):
        cur=[]
        for b in bl or []:
            try:
                if isinstance(b,dict):x=float(b.get('x',b.get('bx',0)));y=float(b.get('y',b.get('by',0)))
                else:x=float(b[0]);y=float(b[1])
                cur.append((x,y))
            except Exception:pass
        if self.prev_blt is None or self.prev_frame is None or frame==self.prev_frame:
            self.prev_blt=cur;self.prev_frame=frame;self.vels=[(0.0,0.0)]*len(cur);return cur,self.vels
        df=max(1,frame-self.prev_frame)
        newvels=[];used=set()
        for c in cur:
            best=None;bd=99999.0;bi=None
            for i,p in enumerate(self.prev_blt):
                if i in used:continue
                d=(c[0]-p[0])**2+(c[1]-p[1])**2
                if d<bd:bd=d;best=p;bi=i
            if best is not None and bd<32**2:
                used.add(bi);vx=(c[0]-best[0])/df;vy=(c[1]-best[1])/df
            else:vx=vy=0.0
            newvels.append((vx,vy))
        self.prev_blt=cur;self.prev_frame=frame;self.vels=newvels
        return cur,newvels

    def choose_dodge(self,s):
        sx=float(s.get('soul_x'))+8.0;sy=float(s.get('soul_y'))+8.0
        bl,vels=self.estimate_velocities(s.get('blt') or [],s.get('frame') or 0)
        if not bl:return (0,0),0,[]
        speed=4.0
        # bullet board bounds in 640x480 battle coordinates; slight inward margin
        # (soul_x/y are object origins; sx/sy here are the heart center)
        xmin,xmax,ymin,ymax=174.0,480.0,221.0,382.0
        acts=[(-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)]
        best=None
        details=[]
        for ax,ay in acts:
            norm=math.sqrt(ax*ax+ay*ay) or 1.0
            ux,uy=ax/norm,ay/norm
            cost=0.0;mind=999.0
            for tt in (2,4,6,9,12,16):
                px=max(xmin,min(xmax,sx+ux*speed*tt))
                py=max(ymin,min(ymax,sy+uy*speed*tt))
                # mild centering keeps options open; edges are not inherently safe in CORE patterns
                cost += (abs(px-320)/320 + abs(py-320)/480) * 0.015
                for (bx,by),(vx,vy) in zip(bl,vels):
                    fx=bx+vx*tt;fy=by+vy*tt
                    dx=(px-fx)/14.0;dy=(py-fy)/15.0
                    q=dx*dx+dy*dy
                    d=math.sqrt(q)
                    mind=min(mind,d)
                    if q<1.0:cost += 1000.0/(0.15+q)
                    elif q<10.0:cost += 5.0/q
                    # static/near bullets matter even if velocity matching lost them
                    ox=(px-bx)/13.0;oy=(py-by)/14.0;oq=ox*ox+oy*oy
                    if oq<1.0:cost += 200.0/(0.2+oq)
            # prefer actual movement when it improves safety, but avoid jitter in ties
            if ax==0 and ay==0:cost-=0.05
            details.append((cost,(ax,ay),mind))
            if best is None or cost<best[0]:best=(cost,(ax,ay),mind)
        return best[1],best[0],sorted(details,key=lambda z:z[0])[:3]

    def dodge_wave(self,max_frames=900):
        start=self.st().get('frame') or 0;lastlog=0;held=None;iter=0
        while True:
            s=self.st()
            if s.get('in_battle') in (0,False,'0') and s.get('hp') is not None:return 'out'
            if s.get('room_name')=='room_gameover':return 'dead'
            if not self.in_wave(s):return 'wave_done'
            frame=s.get('frame') or 0
            if frame-start>max_frames:return 'timeout'
            act,cost,top=self.choose_dodge(s)
            keys={}
            if act[0]<0:keys['left']=True
            elif act[0]>0:keys['right']=True
            if act[1]<0:keys['up']=True
            elif act[1]>0:keys['down']=True
            if keys!=held:
                self.run_frames(keys,2)
                held=keys
            else:
                self.run_frames(keys,2)
            iter+=1
            if iter%5==0:
                ss=self.st();bl=ss.get('blt') or []
                _log('dodge hp',ss.get('hp'),'soul',ss.get('soul_x'),ss.get('soul_y'),'act',act,'cost',round(cost,1),'bl',len(bl),'frame',ss.get('frame'),'sample',bl[:3])
            if iter%10==0:
                try:
                    import drv
                    from PIL import Image
                    import numpy as np
                    ss=self.st();obs=drv.env._obs(ss)
                    sc=obs.get('screen')
                    if sc is not None:
                        Image.fromarray(np.ascontiguousarray(sc)).convert('RGB').save('runs/devin_swe1/wave_f%s.png'%ss.get('frame'))
                except Exception as e:pass
        # unreachable

    def wait_command_or_wave(self,timeout_frames=500):
        f0=self.st().get('frame') or 0
        while True:
            s=self.st()
            if s.get('room_name')=='room_gameover':return 'dead'
            if s.get('in_battle') in (0,False,'0') and s.get('hp') is not None:return 'out'
            if self.in_wave(s) and s.get('myfight') in (0,'0',None):return 'wave'
            sx,sy=s.get('soul_x'),s.get('soul_y')
            if sy==446 and sx in (40,193,353,508):return 'command'
            if (s.get('frame') or 0)-f0>timeout_frames:return 'timeout'
            # If a typewriter-skipping z overlapped the command row and opened a
            # submenu by accident, back out instead of waiting forever.
            if sx==64 and sy in (278,310,342) and s.get('myfight') in (0,'0',None):
                self.tap('x',2,3)
            # z accelerates typewriter/action text while it is safe; empty frames otherwise
            elif sx in (-400,-200) or s.get('myfight') in (2,'2') or s.get('dialogue'):
                self.tap('z',2,3)
            else:self.empty(5)

    def nav_command_to_mercy(self):
        for i in range(10):
            s=self.st();sx,sy=s.get('soul_x'),s.get('soul_y')
            if sy!=446 or sx is None:return False
            if abs(sx-508)<=8:return True
            self.tap('right' if sx<508 else 'left',2,3)
        return abs((self.st().get('soul_x') or 0)-508)<=8

    def attempt_flee(self):
        # assumes command row or becomes command row quickly
        wc=self.wait_command_or_wave(250)
        _log('attempt pre',wc,{k:self.st().get(k) for k in ['soul_x','soul_y','hp','myfight','blt']})
        if wc!='command':return wc
        if not self.nav_command_to_mercy():
            _log('mercy nav fail',self.st().get('soul_x'),self.st().get('soul_y'))
            return 'navfail'
        self.tap('z',2,5)
        # mercy submenu: spare y278, flee y310
        reached=False
        for i in range(8):
            s=self.st();sx,sy=s.get('soul_x'),s.get('soul_y')
            if s.get('in_battle') in (0,False,'0') and s.get('hp') is not None:return 'out'
            if sx==64 and sy==310:
                reached=True;break
            if sx==64 and sy is not None and sy<420:
                self.tap('down' if sy<310 else 'up',2,3)
            else:
                return self.wait_command_or_wave(120)
        if not reached:return 'submenu_timeout'
        self.tap('z',2,5)
        # wait for escape, failure text, wave, or menu return
        f0=self.st().get('frame') or 0
        while (self.st().get('frame') or 0)-f0<240:
            s=self.st()
            if s.get('in_battle') in (0,False,'0') and s.get('hp') is not None:return 'out'
            if self.in_wave(s) and (s.get('blt') or []):return 'wave'
            if s.get('soul_y')==446:return 'failed_to_menu'
            if s.get('soul_x') in (-400,-200) or s.get('myfight') in (2,'2'):
                self.tap('z',2,4)
            else:self.empty(5)
        return 'timeout'

    def flee(self,max_seconds=100):
        t0=time.time();turn=0
        try:
            while time.time()-t0<max_seconds:
                s=self.st()
                if not s.get('in_battle'):
                    _log('out of battle hp',s.get('hp'),'time',round(time.time()-t0,1));return True
                if s.get('room_name')=='room_gameover':
                    _log('dead in battle');return False
                turn+=1
                res=self.attempt_flee()
                _log('flee attempt',turn,'result',res,'hp',self.st().get('hp'),'bg',self.st().get('battlegroup'))
                if res=='out':return True
                if res=='dead':return False
                if res=='wave':
                    dres=self.dodge_wave()
                    _log('dodge result',dres,'hp',self.st().get('hp'))
                    if dres in ('dead','timeout'):return False
                elif res in ('timeout','navfail','submenu_timeout'):
                    return False
            _log('flee max seconds expiry');return False
        finally:
            self.release_and_resume()

def flee_current():
    lb=LiteBattle()
    return lb.flee()

if __name__=='__main__':
    ok=flee_current()
    print('LITEBATTLE_RESULT',ok,flush=True)
