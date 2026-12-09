"""Frame-stepped pacifist controller for scripted CORE Madjick (battlegroup 59).

Madjick cannot be fled in this scripted encounter. Pacifist route believed:
Stare at Chaser Orb and Corner Orb on separate turns, then Spare.  The class
keeps the process suspended except for bounded frame steps and logs rich battle
telemetry so failures are diagnosable.
"""
import sys,time,math
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
from litebattle import LiteBattle,_log

MLOG='runs/devin_swe1/madjick_log.txt'
def mlog(*a):
    print(*a,flush=True)
    try:
        with open(MLOG,'a',encoding='utf8') as f:f.write('%.2f '%time.time()+' '.join(map(str,a))+'\n')
    except Exception:pass

class MadjickBattle(LiteBattle):

    def cv_bullets(self):
        """Detect visible attack components inside Madjick's bullet board.

        The harness blt list is empty for this enemy.  Within the board there
        are normally no persistent white/bright objects except attacks and the
        red heart, so broad connected-component detection is more robust than
        ring-core-specific detection.  Nearby duplicate pieces (ring rim/core)
        are merged by suppression; red/soul-like components are ignored.
        """
        try:
            import drv,cv2,numpy as np
            obs=drv.env._obs(self.st());a=obs.get('screen')
            if a is None:return []
            # visible board interior; excludes border and all menu/HP text
            x0,x1,y0,y1=168,486,214,388
            crop=a[y0:y1,x0:x1]
            bright=(crop.max(axis=2)>85).astype('uint8')
            n,lab,stats,cents=cv2.connectedComponentsWithStats(bright,8)
            s=self.st();sx=s.get('soul_x') or -999;sy=s.get('soul_y') or -999
            scx,scy=sx+8.0,sy+8.0
            raw=[]
            for i in range(1,n):
                x,y,w,h,area=stats[i]
                if area<8 or area>1400 or w>100 or h>100:continue
                cx=float(cents[i][0]+x0);cy=float(cents[i][1]+y0)
                # The corner-orb launchers are persistent decorative rings at the
                # board corners.  They are not moving bullets, but broad CV otherwise
                # treats them as permanent threats and herds the soul into the opposite wall.
                if any((cx-qx)**2+(cy-qy)**2<14**2 for qx,qy in ((180,237),(455,237),(180,367),(455,367))):
                    continue
                # ignore red-dominant components (the heart); do not spatially
                # ignore objects near the soul, because close bullets are the threat
                yy,xx=np.nonzero(lab==i)
                if len(xx):
                    pix=crop[yy,xx];mean=pix.mean(axis=0)
                    if mean[0]>mean[1]*1.6+25 and mean[0]>mean[2]*1.6+25:continue
                raw.append((cx,cy,int(area),int(w),int(h)))
            # merge nested fragments of the same bullet: keep larger component first
            raw.sort(key=lambda z:z[2],reverse=True)
            out=[]
            for cx,cy,area,w,h in raw:
                if all((cx-qx)**2+(cy-qy)**2>13**2 for qx,qy in out):
                    out.append((cx,cy))
            return out
        except Exception:
            return []

    def estimate_cv_vels(self,cur,frame):
        if not hasattr(self,'_cvprev'):self._cvprev=None;self._cvprevframe=None
        prev=self._cvprev;pf=self._cvprevframe
        vels=[]
        if prev is None or pf is None or frame==pf:
            vels=[(0.0,0.0)]*len(cur)
        else:
            df=max(1,frame-pf);used=set()
            for c in cur:
                best=None;bd=99999.0;bi=None
                for i,p in enumerate(prev):
                    if i in used:continue
                    d=(c[0]-p[0])**2+(c[1]-p[1])**2
                    if d<bd:bd=d;best=p;bi=i
                if best is not None and bd<35**2:
                    used.add(bi);vels.append(((c[0]-best[0])/df,(c[1]-best[1])/df))
                else:vels.append((0.0,0.0))
        self._cvprev=list(cur);self._cvprevframe=frame
        return vels

    def dodge_wave(self,max_frames=850):
        """CV reactive dodge for Madjick's otherwise invisible ring bullets."""
        start=self.st().get('frame') or 0
        iter=0;acts=[(-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)]
        while True:
            s=self.st()
            if s.get('room_name')=='room_gameover':return 'dead'
            if s.get('in_battle') in (0,False,'0') and s.get('hp') is not None:return 'out'
            if not self.in_wave(s):return 'wave_done'
            frame=s.get('frame') or 0
            if frame-start>max_frames:return 'timeout'
            sx,sy=s.get('soul_x'),s.get('soul_y')
            if sx is None or sy is None:
                self.empty(3);continue
            bl=self.cv_bullets()
            vels=self.estimate_cv_vels(bl,frame)
            # state soul is top-left of a ~16px heart; use center for collision geometry
            cx=sx+8.0;cy=sy+8.0
            if not bl:
                # Speech/empty phase or a pattern CV cannot see: never sit still.
                # Broad hexagonal orbit around the large board; this reduced damage
                # substantially even before bullet detection existed.
                if not hasattr(self,'_orbit_ti'):self._orbit_ti=0
                targets=[(400,315),(365,356),(280,356),(238,315),(280,274),(365,274)]
                tx,ty=targets[self._orbit_ti]
                if abs(tx-sx)+abs(ty-sy)<24:self._orbit_ti=(self._orbit_ti+1)%len(targets);tx,ty=targets[self._orbit_ti]
                keys={}
                if sx<184:keys['right']=True
                elif sx>452:keys['left']=True
                elif tx>sx+4:keys['right']=True
                elif tx<sx-4:keys['left']=True
                if sy<264:keys['down']=True
                elif sy>366:keys['up']=True
                elif ty>sy+4:keys['down']=True
                elif ty<sy-4:keys['up']=True
                if not keys:keys['right' if self._orbit_ti in (0,1,5) else 'left']=True
                self.run_frames(keys,2)
                iter+=1
                if iter%6==0:
                    ss=self.st();mlog('orbitfall hp',ss.get('hp'),'soul',ss.get('soul_x'),ss.get('soul_y'),'tgt',tx,ty,'frame',ss.get('frame'))
                continue
            xmin,xmax,ymin,ymax=176.0,472.0,224.0,378.0
            speed=4.0
            best=None
            for ax,ay in acts:
                norm=math.sqrt(ax*ax+ay*ay) or 1.0
                ux,uy=ax/norm,ay/norm
                cost=0.0;mind=999.0
                for tt in (3,6,9,13,17,22):
                    px=max(xmin,min(xmax,cx+ux*speed*tt))
                    py=max(ymin,min(ymax,cy+uy*speed*tt))
                    # weak centering plus a real edge penalty; corners are where
                    # triangle bullets converge and where the old controller died.
                    cost += (abs(px-320)/160.0 + abs(py-315)/70.0)*0.025
                    edge=min(px-xmin,xmax-px,py-ymin,ymax-py)
                    if edge<28.0:cost += (28.0-edge)*1.6
                    for (bx,by),(vx,vy) in zip(bl,vels):
                        fx=bx+vx*tt;fy=by+vy*tt
                        dx=(px-fx)/18.0;dy=(py-fy)/18.0
                        q=dx*dx+dy*dy
                        mind=min(mind,q)
                        if q<1.0:cost += 1200.0/(0.10+q)
                        elif q<12.0:cost += 8.0/q
                        # current positions matter even before velocity lock
                        ox=(px-bx)/17.0;oy=(py-by)/17.0;oq=ox*ox+oy*oy
                        if oq<1.0:cost += 250.0/(0.15+oq)
                # prefer motion: Madjick bullets are homing/chasing and stationary is lethal
                if ax==0 and ay==0:cost += 0.8
                if best is None or cost<best[0]:best=(cost,(ax,ay),mind)
            act=best[1] if best else (0,0)
            keys={}
            if act[0]<0:keys['left']=True
            elif act[0]>0:keys['right']=True
            if act[1]<0:keys['up']=True
            elif act[1]>0:keys['down']=True
            self.run_frames(keys,2)
            iter+=1
            if iter%6==0:
                ss=self.st()
                mlog('cvdodge hp',ss.get('hp'),'soul',ss.get('soul_x'),ss.get('soul_y'),'act',act,'cost',round(best[0],1),'mind',round(best[2],2),'cvbl',bl,'vels',[(round(a,2),round(b,2)) for a,b in vels],'frame',ss.get('frame'))
            if iter%10==0:
                try:
                    import drv
                    from PIL import Image
                    import numpy as np
                    ss=self.st();sc=drv.env._obs(ss).get('screen')
                    if sc is not None:Image.fromarray(np.ascontiguousarray(sc)).convert('RGB').save('runs/devin_swe1/wave_f%s.png'%ss.get('frame'))
                except Exception:pass

    def nav_command(self,tx):
        for i in range(12):
            s=self.st();sx,sy=s.get('soul_x'),s.get('soul_y')
            if sy!=446 or sx is None:return False
            if sx==tx:return True
            self.tap('right' if sx<tx else 'left',2,4)
        return self.st().get('soul_x')==tx and self.st().get('soul_y')==446

    def wait_pos(self,xs,ys,timeout_frames=160):
        f0=self.st().get('frame') or 0
        if not isinstance(xs,(tuple,list,set)):xs=(xs,)
        if not isinstance(ys,(tuple,list,set)):ys=(ys,)
        while (self.st().get('frame') or 0)-f0<timeout_frames:
            s=self.st()
            if s.get('room_name')=='room_gameover':return 'dead'
            if s.get('in_battle') in (0,False,'0') and s.get('hp') is not None:return 'out'
            if self.in_wave(s) and s.get('myfight') in (0,'0',None):return 'wave'
            if s.get('soul_x') in xs and s.get('soul_y') in ys:return 'pos'
            if s.get('soul_y')==446:return 'command'
            if s.get('soul_x') in (-400,-200) or s.get('myfight') in (2,'2'):
                self.tap('z',2,3)
            else:self.empty(4)
        return 'timeout'

    def wait_after_action(self,timeout_frames=500):
        """Advance action/flavor text until wave, command row, or battle end."""
        f0=self.st().get('frame') or 0
        while (self.st().get('frame') or 0)-f0<timeout_frames:
            s=self.st()
            if s.get('room_name')=='room_gameover':return 'dead'
            if s.get('in_battle') in (0,False,'0') and s.get('hp') is not None:return 'out'
            if self.in_wave(s) and s.get('myfight') in (0,'0',None):return 'wave'
            if s.get('soul_y')==446:return 'command'
            # z only while soul is hidden/typewriter context, never when command row is active
            if s.get('soul_x') in (-400,-200) or s.get('myfight') in (2,'2'):
                self.tap('z',2,4)
            else:self.empty(5)
        return 'timeout'

    def survive_if_wave(self,why):
        s=self.st()
        if self.in_wave(s):
            mlog('wave start',why,'hp',s.get('hp'),'soul',s.get('soul_x'),s.get('soul_y'),'frame',s.get('frame'))
            r=self.dodge_wave(max_frames=850)
            ss=self.st()
            mlog('wave end',why,r,'hp',ss.get('hp'),'soul',ss.get('soul_x'),ss.get('soul_y'),'frame',ss.get('frame'))
            return r
        return 'no_wave'

    def act_stare(self,target):
        """Use ACT -> Madjick -> Stare -> chaser/corner orb. target='chaser' or 'corner'."""
        wc=self.wait_command_or_wave(350)
        mlog('stare pre',target,wc,{k:self.st().get(k) for k in ['soul_x','soul_y','hp','myfight','frame']})
        if wc=='wave':
            r=self.survive_if_wave('pre-stare-'+target)
            if r in ('dead','timeout'):return r
            wc=self.wait_command_or_wave(250)
        if wc!='command':return wc
        if not self.nav_command(193):return 'act_navfail'
        self.tap('z',2,6)  # ACT -> enemy list
        r=self.wait_pos(64,278,120)
        mlog('enemylist wait',r,{k:self.st().get(k) for k in ['soul_x','soul_y','myfight']})
        if r!='pos':return 'enemylist_'+r
        self.tap('z',2,6)  # select Madjick -> action list
        # move from Check y278 to Stare y310
        self.tap('down',2,4)
        s=self.st();mlog('after stare down',s.get('soul_x'),s.get('soul_y'))
        if not (s.get('soul_x')==64 and s.get('soul_y')==310):return 'stare_posfail'
        self.tap('z',2,6)  # Stare -> orb choice
        # choose right column for corner; chaser is default left
        if target=='corner':
            self.tap('right',2,4)
            s=self.st();mlog('after orb right',s.get('soul_x'),s.get('soul_y'))
            if not (s.get('soul_x') in (256,316) and s.get('soul_y')==342):return 'orb_posfail'
        else:
            s=self.st();mlog('orb default',s.get('soul_x'),s.get('soul_y'))
            if not (s.get('soul_x')==64 and s.get('soul_y')==342):return 'orb_posfail'
        self.tap('z',2,6)
        res=self.wait_after_action(420)
        mlog('stare action result',target,res,{k:self.st().get(k) for k in ['soul_x','soul_y','hp','myfight','frame']})
        return res

    def spare(self):
        wc=self.wait_command_or_wave(350)
        mlog('spare pre',wc,{k:self.st().get(k) for k in ['soul_x','soul_y','hp','myfight','frame']})
        if wc=='wave':
            r=self.survive_if_wave('pre-spare')
            if r in ('dead','timeout'):return r
            wc=self.wait_command_or_wave(250)
        if wc!='command':return wc
        if not self.nav_command(508):return 'mercy_navfail'
        self.tap('z',2,6)
        # only Spare exists at x64,y278 in this scripted fight
        s=self.st();mlog('mercy menu',s.get('soul_x'),s.get('soul_y'))
        if not (s.get('soul_x')==64 and s.get('soul_y')==278):return 'spare_posfail'
        self.tap('z',2,8)
        res=self.wait_after_action(300)
        mlog('spare result',res,{k:self.st().get(k) for k in ['soul_x','soul_y','hp','myfight','frame']})
        return res

    def pacifist(self,max_seconds=420):
        t0=time.time()
        try:
            # Stare each orb once, surviving waves after each action.
            for target in ('chaser','corner'):
                if time.time()-t0>max_seconds:return False
                res=self.act_stare(target)
                mlog('act_stare_ret',target,res,'hp',self.st().get('hp'))
                if res=='out':return True
                if res in ('dead','timeout') or res.endswith('timeout'):return False
                if res=='wave':
                    r=self.survive_if_wave('after-'+target)
                    if r in ('dead','timeout'):return False
            # Now try to spare. If it is not yet spareable, this consumes a turn;
            # survive and report rather than guessing further actions silently.
            res=self.spare()
            mlog('spare_ret',res,'hp',self.st().get('hp'),'inbattle',self.st().get('in_battle'))
            if res=='out':return True
            if res=='wave':
                r=self.survive_if_wave('after-spare')
                if r in ('dead','timeout'):return False
            return bool(not self.st().get('in_battle'))
        finally:
            self.release_and_resume()

def solve_current():
    return MadjickBattle().pacifist()

if __name__=='__main__':
    print('MADJICK_RESULT',solve_current(),flush=True)
