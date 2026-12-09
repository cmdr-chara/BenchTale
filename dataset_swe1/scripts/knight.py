"""Frame-stepped pacifist controller for CORE Knight Knight (battlegroup60)."""
import sys,time,math
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
from madjick import MadjickBattle,mlog

class KnightBattle(MadjickBattle):
    def __init__(self):
        super().__init__(obs_screen=True)


    def flail_target(self,sx):
        """Find the nearest currently safe x lane in the flail wave.

        The flails/chains are not exported in blt and often merge into huge CV
        components.  They are bright vertical structures, so a column-density
        profile reveals unsafe lanes.  Occupied columns are dilated to account
        for the heart radius.  Rather than chasing the centre of the widest gap
        (which caused lethal crossings when lanes changed phase), stay put when
        the current lane is still safe and otherwise move to the nearest safe x.
        Returns (target_x, white_score, safe_runs).
        """
        try:
            import drv,numpy as np
            a=drv.env._obs(self.st()).get('screen')
            if a is None:return None,0,[]
            sub=a[224:376,180:465]
            white=(sub.min(axis=2)>150)
            col=white.sum(axis=0)
            threat=(col>=12).astype('uint8')
            dil=threat.copy()
            for i in list(np.where(threat)[0]):
                lo=max(0,int(i)-16);hi=min(len(dil),int(i)+17);dil[lo:hi]=1
            runs=[];st=None
            for i,v in enumerate(dil):
                if not v and st is None:st=i
                if v and st is not None:runs.append((st,i-1));st=None
            if st is not None:runs.append((st,len(dil)-1))
            if not runs:return None,int(white.sum()),[]
            xi=max(0,min(len(dil)-1,int(round(sx-180.0))))
            absruns=[(a+180,b+180,b-a+1) for a,b in runs]
            currun=next((r for r in runs if r[0]<=xi<=r[1]),None)
            # Narrow gaps close lethally before the input loop can react.  Stay only
            # in a comfortably wide lane; otherwise pre-position near the centre of
            # the best wide lane instead of waiting for the current lane to become
            # occupied.  Distance is a mild penalty so we do not oscillate across
            # the board between equally good lanes.
            if currun is not None and currun[1]-currun[0]+1>=42:
                return sx,int(white.sum()),absruns
            best=None
            for a,b in runs:
                width=b-a+1
                center=(a+b)/2.0
                # prefer wide lanes, then nearby lanes; shrink target slightly off
                # the exact center toward the side we are already on
                key=(-width,abs(center-xi))
                if best is None or key<best[0]:best=(key,a,b,width,center)
            if best is None:
                return (sx if currun is not None else None),int(white.sum()),absruns
            _,a,b,width,center=best
            inset=min(8.0,max(0.0,(width-10)/2.0))
            target=center+inset*(1.0 if xi>center else -1.0)
            return target+180.0,int(white.sum()),absruns
        except Exception:
            return None,0,[]


    def knight_cv_action(self,s,cv,frame):
        """Reactive MPC for the radial starburst using visible bullets only.

        The bridge blt rows for this pattern expose the emitter/spawn metadata,
        not usable projectile positions: every row sits near (312,254) while the
        visible sprites spread across the board.  CV centroids plus short-term
        velocity tracking are therefore the only trustworthy model.  Ignore the
        static central emitter and evaluate a short constant-input trajectory.
        """
        cur=[]
        for x,y in cv or []:
            try:x=float(x);y=float(y)
            except Exception:continue
            if math.hypot(x-314.5,y-257.5)<17.0:continue
            if x<174.0 or x>482.0 or y<220.0 or y>383.0:continue
            cur.append((x,y))
        if not cur:return (0,0)
        vels=self.estimate_cv_vels(cur,frame)
        sx=float(s.get('soul_x'))+8.0;sy=float(s.get('soul_y'))+8.0
        xmin,xmax,ymin,ymax=176.0,474.0,224.0,376.0
        speed=4.0
        acts=[(-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)]
        best=None
        for ax,ay in acts:
            norm=math.sqrt(ax*ax+ay*ay) or 1.0
            ux,uy=ax/norm,ay/norm
            cost=0.0
            for tt in (2,4,6,9,12,16,21):
                px=max(xmin,min(xmax,sx+ux*speed*tt))
                py=max(ymin,min(ymax,sy+uy*speed*tt))
                cost+=(abs(px-320.0)/160.0+abs(py-315.0)/75.0)*0.018
                edge=min(px-xmin,xmax-px,py-ymin,ymax-py)
                if edge<20.0:cost+=(20.0-edge)*0.45
                for (bx,by),(vx,vy) in zip(cur,vels):
                    fx=bx+vx*tt;fy=by+vy*tt
                    dx=(px-fx)/15.0;dy=(py-fy)/15.0
                    q=dx*dx+dy*dy
                    if q<1.0:cost+=1500.0/(0.08+q)
                    elif q<10.0:cost+=10.0/q
                    ox=(px-bx)/14.0;oy=(py-by)/14.0
                    oq=ox*ox+oy*oy
                    if oq<1.0:cost+=300.0/(0.12+oq)
            if ax==0 and ay==0:cost+=0.18
            if best is None or cost<best[0]:best=(cost,(ax,ay))
        return best[1] if best else (0,0)

    def exact_action(self,s):
        """Two-quanta exact-metadata MPC for bridge bullets.

        Per project notes, blt rows are [x,y,speed*10,direction,typecode].
        Direction follows GameMaker convention: 0 right, 90 up, so y velocity
        is -sin(direction).  Replanning every two frames handles curved/homing
        deviations better than the old nearest-neighbor velocity estimator.
        """
        raw=s.get('blt') or []
        sps=[]
        for b in raw:
            try:sps.append(float(b[2])/10.0 if len(b)>2 else 0.0)
            except Exception:pass
        medsp=(sorted(sps)[len(sps)//2] if sps else 0.0)
        # Slow dense bursts are the small radial star sprites, whose exported
        # x/y is already almost centered (the central spawn visually verifies
        # this).  Fast linear waves are the larger dagger/sword sprites that
        # motivated the original +10/+10 top-left correction.  Treating the
        # radial stars as large daggers shifts every threat down-right and
        # explains the bottom-right corner deaths.
        smallradial=medsp<2.5
        xoff=yoff=(4.0 if smallradial else 10.0)
        half=(13.0 if smallradial else 18.0)
        self._exact_model=('radial' if smallradial else 'dagger')
        tr=[]
        for b in raw:
            try:
                x=float(b[0])+xoff;y=float(b[1])+yoff
                sp=float(b[2])/10.0 if len(b)>2 else 0.0
                di=math.radians(float(b[3])) if len(b)>3 else 0.0
                tr.append((x,y,sp,di))
            except Exception:pass
        if not tr:return None
        def bpos(b,f):
            x,y,sp,di=b
            return (x+sp*math.cos(di)*f,y-sp*math.sin(di)*f)
        def clear(hx,hy,bx,by):
            ax=abs(bx-hx);ay=abs(by-hy);ox=half-ax;oy=half-ay
            if ox>0 and oy>0:return -min(ox,oy)*4.0
            return math.hypot(max(0.0,-ox),max(0.0,-oy))
        acts=[(-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)]
        sx=float(s.get('soul_x'));sy=float(s.get('soul_y'))
        best=None
        for a1 in acts:
            for a2 in acts:
                hx=sx+8.0;hy=sy+8.0;worst=999.0;risk=0.0
                seq=[a1]*5+[a2]*5
                for f,(dx,dy) in enumerate(seq,1):
                    hx+=dx*4.0;hy+=dy*4.0
                    hx=max(174.0,min(480.0,hx));hy=max(221.0,min(382.0,hy))
                    for b in tr:
                        bx,by=bpos(b,f)
                        cl=clear(hx,hy,bx,by)
                        worst=min(worst,cl)
                        if cl<9.0:risk+=(9.0-cl)*(11.0-f)
                home=math.hypot(hx-320.0,hy-300.0)
                edge=min(hx-174.0,480.0-hx,hy-221.0,382.0-hy)
                # Dense CORE patterns punish cornering; reward clearance first,
                # then preserve a central/edge buffer rather than jittering.
                score=worst*12.0-risk-home*.6+min(edge,30.0)*2.5
                if best is None or score>best[0]:best=(score,a1,worst,risk)
        return best

    def survive_if_wave(self,why):
        self._wave_tag=why
        return super().survive_if_wave(why)

    def dodge_wave(self,max_frames=850):
        """Hybrid Knight Knight dodge.

        Knight Knight's projectiles may be exposed through harness blt telemetry
        (unlike Madjick).  Use telemetry whenever present, fall back to the broad
        CV detector, and keep orbiting when neither source has a projectile yet.
        """
        start=self.st().get('frame') or 0;iter=0
        if not hasattr(self,'_orbit_ti'):self._orbit_ti=0
        while True:
            s=self.st()
            if s.get('room_name')=='room_gameover':return 'dead'
            if s.get('in_battle') in (0,False,'0') and s.get('hp') is not None:return 'out'
            if not self.in_wave(s):
                if s.get('hp') is None or s.get('frame') is None or s.get('soul_x') is None:
                    self.empty(3);continue
                return 'wave_done'
            frame=s.get('frame') or 0
            if frame-start>max_frames:return 'timeout'
            sx,sy=s.get('soul_x'),s.get('soul_y')
            if sx is None or sy is None:
                self.empty(3);continue
            raw=s.get('blt') or []
            cv=self.cv_bullets()
            keys={};mode='orbit'
            fltx=None;flscore=0
            if not raw:
                fltx,flscore,flruns=self.flail_target(sx+8.0)
            if not raw and fltx is not None:
                # Knight Knight's flail-wall wave is not exported in blt.  Track
                # the visible vertical-chain density and sit in the widest live gap;
                # fixed left/center parking is unsafe because the lanes change phase.
                mode='flailgap'
                if sx+8.0>fltx+3:keys['left']=True
                elif sx+8.0<fltx-3:keys['right']=True
                if sy<302:keys['down']=True
                elif sy>326:keys['up']=True
                self.run_frames(keys,2)
                iter+=1
                if iter%5==0:
                    ss=self.st();mlog('kdodge',mode,'hp',ss.get('hp'),'soul',ss.get('soul_x'),ss.get('soul_y'),'tx',round(fltx,1),'flscore',flscore,'runs',flruns,'keys',keys,'raw',len(raw),'cv',cv[:4],'frame',ss.get('frame'))
                if iter%3==0:
                    try:
                        import drv
                        from PIL import Image
                        import numpy as np
                        ss=self.st();sc=drv.env._obs(ss).get('screen')
                        if sc is not None:Image.fromarray(np.ascontiguousarray(sc)).convert('RGB').save('runs/devin_swe1/kwave_f%s.png'%ss.get('frame'))
                    except Exception:pass
                continue
            if raw or cv:
                act=None
                sps=[]
                for b in raw:
                    try:sps.append(float(b[2])/10.0 if len(b)>2 else 0.0)
                    except Exception:pass
                medsp=(sorted(sps)[len(sps)//2] if sps else 0.0)
                # The dense Sing waves are radial starbursts.  Their blt rows are
                # spawn/emitter records clustered near (312,254), not actual bullet
                # positions, so exact MPC herds the soul into the bottom-right wall.
                # Prefer visible projectile centroids for slow bursts.
                if cv and medsp<2.5:
                    act=self.knight_cv_action(s,cv,frame)
                    mode='radcv'
                elif raw:
                    ex=self.exact_action(s)
                    if ex:act=ex[1]
                    mode='exact'
                if act is None and cv:
                    act=self.knight_cv_action(s,cv,frame)
                    mode='cv'
                if act is None:
                    s2=dict(s);s2['blt']=raw or cv
                    act,cost,top=self.choose_dodge(s2)
                    mode='fallback'
                if act[0]<0:keys['left']=True
                elif act[0]>0:keys['right']=True
                if act[1]<0:keys['up']=True
                elif act[1]>0:keys['down']=True
            else:
                targets=[(400,315),(365,356),(280,356),(238,315),(280,274),(365,274)]
                tx,ty=targets[self._orbit_ti]
                if abs(tx-sx)+abs(ty-sy)<24:
                    self._orbit_ti=(self._orbit_ti+1)%len(targets);tx,ty=targets[self._orbit_ti]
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
            if iter%5==0:
                ss=self.st()
                try:
                    xs=[b[0] for b in raw];ys=[b[1] for b in raw]
                    rng=(min(xs),max(xs),min(ys),max(ys)) if raw else None
                except Exception:rng=None
                mlog('kdodge',mode,'hp',ss.get('hp'),'soul',ss.get('soul_x'),ss.get('soul_y'),'keys',keys,'raw',len(raw),'rng',rng,'cv',cv[:5],'frame',ss.get('frame'),'blsample',(raw or [])[:8])
            if iter%4==0:
                try:
                    from PIL import Image
                    import numpy as np
                    ss=self.st();sc=self.env._obs(ss).get('screen')
                    if sc is not None:Image.fromarray(np.ascontiguousarray(sc)).convert('RGB').save('runs/devin_swe1/kwave_f%s.png'%ss.get('frame'))
                except Exception as e:mlog('kwave shot err',type(e).__name__,e)

    def act_sing(self):
        wc=self.wait_command_or_wave(350)
        mlog('sing pre',wc,{k:self.st().get(k) for k in ['soul_x','soul_y','hp','myfight','frame']})
        if wc=='wave':
            r=self.survive_if_wave('pre-sing')
            if r in ('dead','timeout'):return r
            wc=self.wait_command_or_wave(250)
        if wc!='command':return wc
        if not self.nav_command(193):return 'act_navfail'
        self.tap('z',2,6)  # ACT -> enemy list
        r=self.wait_pos(64,278,120)
        mlog('knight enemylist wait',r,{k:self.st().get(k) for k in ['soul_x','soul_y','myfight']})
        if r!='pos':return 'enemylist_'+r
        self.tap('z',2,6)  # select Knight Knight -> actions
        self.tap('down',2,4)  # Check y278 -> Sing y310
        s=self.st();mlog('after sing down',s.get('soul_x'),s.get('soul_y'))
        if not (s.get('soul_x')==64 and s.get('soul_y')==310):return 'sing_posfail'
        self.tap('z',2,6)
        res=self.wait_after_action(430)
        mlog('sing action result',res,{k:self.st().get(k) for k in ['soul_x','soul_y','hp','myfight','frame']})
        return res

    def pacifist(self,max_seconds=500):
        t0=time.time()
        try:
            # Vanilla-code operator hint: three Sings make Knight Knight sleepy enough to spare
            # in the observed runtime.  A premature spare after two caused an extra
            # radial wave that cost 12 HP in the hp20 control run.
            for n in (1,2,3):
                if time.time()-t0>max_seconds:return False
                res=self.act_sing()
                mlog('act_sing_ret',n,res,'hp',self.st().get('hp'),'msg',repr(self.st().get('msg')))
                if res=='out':return True
                if res in ('dead','timeout') or res.endswith('timeout'):return False
                if res=='wave':
                    r=self.survive_if_wave('after-sing%d'%n)
                    if r in ('dead','timeout'):return False
            res=self.spare()
            mlog('knight spare_ret',res,'hp',self.st().get('hp'),'inbattle',self.st().get('in_battle'),'msg',repr(self.st().get('msg')))
            if res=='out':return True
            if res in ('dead','timeout') or res.endswith('timeout'):return False
            if res=='wave':
                r=self.survive_if_wave('after-spare')
                if r in ('dead','timeout'):return False
                # If even the three-Sing spare desynced, retry the spare once
                # rather than silently giving up.
                res=self.spare()
                return res=='out'
            return bool(self.st().get('in_battle') in (0,False,'0') and self.st().get('hp') is not None)
        finally:
            self.release_and_resume()

def solve_current():return KnightBattle().pacifist()
if __name__=='__main__':print('KNIGHT_RESULT',solve_current(),flush=True)
