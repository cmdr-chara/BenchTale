"""Reactive controller for room_fastbattle colored laser-wall microsegments.

This is deliberately independent from the Undyne spear dodger: laser fastbattles
use vertical orange/blue walls rather than falling white spears.  Orange is safe
while moving, blue while stationary; horizontal positioning still matters because
walls are narrow and sweep across the board.  The module logs dense telemetry and
screenshots whenever it runs so the model can be corrected empirically.
"""
import sys,time,os
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key

def log(*a):print(*a,flush=True)

def groups(mask,minw=1):
    out=[]
    for i,v in enumerate(mask):
        if v and (not out or i>out[-1][1]+1):out.append([i,i])
        elif v:out[-1][1]=i
    return [(a,b) for a,b in out if b-a+1>=minw]

def scan_colorwall():
    """Return heart x/y and colored vertical beam groups in original screen coords."""
    try:
        obs=drv.env._obs(drv.env.ipc.wait_state(timeout=2));a=obs['screen']
        if a is None:return None
        import numpy as np
        # fastbattle board, original 640x480 coordinates
        x0,x1,y0,y1=250,555,245,392
        sub=a[y0:y1,x0:x1]
        red=(sub[:,:,0]>180)&(sub[:,:,1]<90)&(sub[:,:,2]<90)
        ys,xs=np.nonzero(red)
        heart=None
        if len(xs)>=8:heart=(x0+float(xs.mean()),y0+float(ys.mean()),int(len(xs)))
        cyan=(sub[:,:,2]>170)&(sub[:,:,1]>90)&(sub[:,:,0]<100)
        orange=(sub[:,:,0]>190)&(sub[:,:,1]>60)&(sub[:,:,1]<200)&(sub[:,:,2]<120)
        def cols(mask):
            counts=mask.sum(axis=0)
            hot=counts>=12
            return [((a+x0+b+x0)/2.0,a+x0,b+x0,int(counts[a:b+1].max())) for a,b in groups(hot)]
        return {'heart':heart,'cyan':cols(cyan),'orange':cols(orange)}
    except Exception as e:
        return None

def dodge_colorwall(maxt=9,observe_only=False):
    """Dodge a laser fastbattle until the room changes.

    Empirical CORE scan: walls sweep left at roughly 160 screen px/s in evenly
    spaced color groups.  Since they span the whole board, horizontal dodging is
    not the primary mechanic; movement state is.  Blue requires the soul to be
    stationary while the wall passes; orange requires motion.  Therefore this
    controller deliberately sits still except when an orange wall is near, and
    preserves the last input through brief heart-detection dropouts.
    """
    t0=time.time();held=set();n=0;lastshot=0;hp0=drv.st().get('hp')
    lasthx=352.0;lasthy=318.0;dirpref=-1
    log('colorwall start hp',hp0,'room',drv.st().get('room_name'),'inter',drv.st().get('interact'))
    def setheld(keys):
        nonlocal held
        want=set(keys)
        if want==held:return
        # Use the benchmark bridge rather than OS key injection.  Bridge input
        # reaches the same keyboard_check callsites deterministically and avoids
        # the 2-4 frame focus/injection latency that made blue walls fatal after
        # orange passes.  send_keys writes the complete key state, so transitions
        # only need one command.
        # fastbattle is free-running rather than explicitly frame-stepped by this
        # loop.  Bridge-only key writes therefore update IPC state without reliably
        # reaching the live keyboard polling path; empirically the heart never
        # displaced and every orange wall hit.  Send real OS key transitions first,
        # and also mirror them into the bridge for any harness-driven frames.
        old=set(held)
        for k in list(old-want):
            try:_os_key(k,False)
            except Exception:pass
        for k in list(want-old):
            try:_os_key(k,True)
            except Exception:pass
        try:
            from undertale_bench.keys import KEY_NAMES
            state={k:False for k in KEY_NAMES}
            for k in want:
                if k in state:state[k]=True
            drv.env.ipc.send_keys(state)
        except Exception:pass
        held=want
    try:
        while time.time()-t0<maxt:
            s=drv.st();room=s.get('room_name')
            if room=='room_gameover':log('colorwall gameover');return False
            if room!='room_fastbattle' and s.get('mv')==1 and time.time()-t0>.5:
                log('colorwall exit hp',s.get('hp'),'room',room,'pos',drv.pos());return True
            sc=scan_colorwall();bl=s.get('blt') or []
            now=time.time()
            if sc and now-lastshot>.45:
                n+=1;lastshot=now
                try:
                    from PIL import Image
                    import numpy as np
                    obs=drv.env._obs(drv.env.ipc.wait_state(timeout=1));im=obs['screen']
                    if im is not None:Image.fromarray(np.ascontiguousarray(im)).convert('RGB').save('runs/devin_swe1/cwall_%03d.png'%n)
                except Exception:pass
            keys=None
            beams=[]
            if sc:
                if sc.get('heart'):
                    lasthx,lasthy,_=sc['heart']
                for c,a,b,mx in sc['cyan']:beams.append(('B',c,a,b))
                for c,a,b,mx in sc['orange']:beams.append(('O',c,a,b))
                beams.sort(key=lambda z:z[1])
                hx=lasthx
                # Walls approach from the right and move left.  A wall is relevant
                # when close to overlap; use generous anticipation because input
                # and screen capture each cost multiple game frames.
                # All observed walls sweep right-to-left.  Choose the next
                # interaction by signed distance, not merely nearest absolute
                # distance: once an orange wall has passed the soul, motion must
                # end immediately so the following blue wall sees a stationary soul.
                vals=[]
                for z in beams:
                    vals.append((z[1]-hx,z))
                orange_overlap=[(d,z) for d,z in vals if z[0]=='O' and -7<d<28]
                blue_close=[(d,z) for d,z in vals if z[0]=='B' and -20<d<72]
                orange_next=[(d,z) for d,z in vals if z[0]=='O' and 0<d<150]
                if hx<292:dirpref=1
                elif hx>500:dirpref=-1
                mkey=['right' if dirpref>0 else 'left']
                if orange_overlap:
                    keys=mkey
                elif blue_close:
                    keys=[]
                elif orange_next:
                    keys=mkey
                else:
                    keys=[]
                if observe_only:keys=[]
            if keys is not None:
                setheld(keys)
            # If heart/beam scan fails, intentionally retain held keys: detection
            # often drops exactly when a bright wall overlaps the red soul.
            if n%3==0 or keys==[]:
                log('cw','%.2f'%(time.time()-t0),'hp',s.get('hp'),'room',room,'heart',sc and sc.get('heart'),'usehx',round(lasthx,1),'B',sc and sc.get('cyan'),'O',sc and sc.get('orange'),'blt',bl[:8],'keys',held,'inter',s.get('interact'))
            time.sleep(.018)
    finally:
        setheld([])
    log('colorwall timeout hp',drv.st().get('hp'),'room',drv.st().get('room_name'))
    return drv.st().get('room_name')!='room_gameover'


def dodge_colorwall_framestep(max_frames=260):
    """Frame-stepped colorwall controller.

    Real-time OS input proved sufficient to move, but release latency was still
    fatal: the soul kept moving for several frames into a blue wall.  The battle
    harness already solves this class of problem by suspending the process and
    advancing exact frames with bridge key state.  Use the same seam here and
    choose movement solely from the nearest upcoming/overlapping colored wall.
    """
    from undertale_bench import UndertaleEnv
    from undertale_bench import suspend as _susp
    from undertale_bench.keys import NO_KEYS
    from undertale_bench.ipc import _os_key,_focus_game
    env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=2,battle_step_frames=1)
    env._attach()
    for _ in range(10):
        try:_susp.resume(env._pid)
        except Exception:pass
    env._paused=False
    def pause():
        if not env._paused:
            try:_susp.suspend(env._pid)
            except Exception:pass
            env._paused=True
    def resume():
        if env._paused:
            try:_susp.resume(env._pid)
            except Exception:pass
            env._paused=False
    def st():return env.ipc.read_state() or {}
    def scan(st):
        try:
            import numpy as np
            a=env._obs(st).get('screen')
            if a is None:return None
            x0,x1,y0,y1=250,555,245,392
            sub=a[y0:y1,x0:x1]
            red=(sub[:,:,0]>180)&(sub[:,:,1]<90)&(sub[:,:,2]<90)
            ys,xs=np.nonzero(red)
            heart=None
            if len(xs)>=8:heart=(x0+float(xs.mean()),y0+float(ys.mean()),int(len(xs)))
            cyan=(sub[:,:,2]>170)&(sub[:,:,1]>90)&(sub[:,:,0]<100)
            orange=(sub[:,:,0]>190)&(sub[:,:,1]>60)&(sub[:,:,1]<200)&(sub[:,:,2]<120)
            def cols(mask):
                counts=mask.sum(axis=0);hot=counts>=12
                return [((a+x0+b+x0)/2.0,a+x0,b+x0,int(counts[a:b+1].max())) for a,b in groups(hot)]
            return heart,cols(cyan),cols(orange)
        except Exception:return None
    log('colorwall framestep start hp',st().get('hp'),'room',st().get('room_name'))
    pause()
    f0=(st().get('frame') or 0);it=0;lasthx=314.5;seenfast=False;heldos=set()
    try:_focus_game()
    except Exception:pass
    try:
        while True:
            s=st();room=s.get('room_name');frame=s.get('frame') or 0
            if room=='room_gameover':log('cwf gameover');return False
            if room=='room_fastbattle':seenfast=True
            if room!='room_fastbattle':
                if seenfast and frame>f0+4:
                    log('cwf exit hp',s.get('hp'),'room',room,'pos',drv.pos());return True
                if not seenfast and frame-f0>100:
                    log('cwf nofast exit hp',s.get('hp'),'room',room,'pos',drv.pos());return True
            if frame-f0>max_frames:
                log('cwf timeout hp',s.get('hp'),'room',room);return room!='room_gameover'
            sc=scan(s)
            heart,B,O=sc if sc else (None,[],[])
            if heart:lasthx=heart[0]
            hx=lasthx
            beams=[]
            for c,a,b,m in B:beams.append(('B',c,a,b))
            for c,a,b,m in O:beams.append(('O',c,a,b))
            # Positive d means approaching from the right.  Overlap is roughly
            # |d|<11 (6px wall plus 16px heart); use anticipation because walls
            # move several pixels per frame.
            overlap=[(z[0],z[1]-hx,z) for z in beams if abs(z[1]-hx)<24]
            upcoming=sorted([(z[1]-hx,z) for z in beams if z[1]-hx>-12],key=lambda q:q[0])
            move=False
            if overlap:
                # If any blue is overlapping, stationary takes precedence.  Otherwise
                # orange overlap/leading edge requires motion.
                move=not any(q[0]=='B' for q in overlap)
            elif upcoming:
                d,z=upcoming[0]
                move=(z[0]=='O' and d<48)
                if z[0]=='B' and d<52:move=False
            # If both colors are close, choose the sooner one; ties favor blue
            # because moving through blue is what killed the live attempt.
            if len(upcoming)>1:
                d0,z0=upcoming[0];d1,z1=upcoming[1]
                if z0[0]!=z1[0] and abs(d0-d1)<10:
                    move=False if ('B' in (z0[0],z1[0])) else move
            keys={}
            if move:
                # Move toward the larger amount of open board so real displacement
                # (not merely key state) is nonzero throughout the orange overlap.
                if hx<330:keys['right']=True
                else:keys['left']=True
            keys2=dict(NO_KEYS);keys2.update(keys)
            wantos=set(keys)
            for k in list(heldos-wantos):
                try:_os_key(k,False)
                except Exception:pass
                heldos.discard(k)
            for k in list(wantos-heldos):
                try:_os_key(k,True)
                except Exception:pass
                heldos.add(k)
            resume()
            try:
                seq=env.ipc.send_keys(keys2);env.ipc.wait_ack(seq,timeout=2)
                env.ipc.wait_frames(1,timeout=2)
            except Exception as e:log('cwf step err',type(e).__name__,e)
            pause()
            it+=1
            if it%12==0 or move:
                ss=st()
                log('cwf',it,'hp',ss.get('hp'),'hx',round(hx,1),'mv',move,'B',B[:4],'O',O[:4],'keys',keys,'frame',ss.get('frame'))
    finally:
        for k in list(heldos):
            try:_os_key(k,False)
            except Exception:pass
        try:
            resume();env.ipc.send_keys(dict(NO_KEYS))
        except Exception:pass
        try:_susp.resume(env._pid)
        except Exception:pass

def handle_if_fastbattle():
    s=drv.st()
    if s.get('room_name')=='room_fastbattle':
        return dodge_colorwall_framestep()
    return None
