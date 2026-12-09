"""Careful CV-reactive crossing of room_fire_core_laserfun.

The key mechanic: cyan/blue lasers punish motion, orange lasers punish stillness.
Overworld beams are fixed, so the safe discipline is to stop before/inside blue
beams and only move through orange or powered-off sections.  The controller also
treats room_fastbattle as a color-wall microsegment rather than z-mashing it.
"""
import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,precise,laserfast
from retrace_core import clear_dialogue

def log(*a):print(*a,flush=True)

def groups(mask):
    out=[]
    for i,v in enumerate(mask):
        if v and (not out or i>out[-1][1]+1):out.append([i,i])
        elif v:out[-1][1]=i
    return [(a,b) for a,b in out]

def scan_overworld():
    """Scan the bridge row for vertical cyan/orange laser columns.

    Returns centers in original screen x pixels.  Player x is normally 320 once
    the camera is scrolling.  Uses several rows because Frisk can occlude a row.
    """
    try:
        obs=drv.env._obs(drv.env.ipc.wait_state(timeout=1));a=obs['screen']
        if a is None:return [],[]
        sub=a[232:326,:,:]
        cyan=(sub[:,:,2]>165)&(sub[:,:,1]>85)&(sub[:,:,0]<105)
        orange=(sub[:,:,0]>185)&(sub[:,:,1]>55)&(sub[:,:,1]<205)&(sub[:,:,2]<130)
        def cols(mask):
            counts=mask.sum(axis=0)
            hot=counts>=10
            return [((a+b)/2.0,a,b,int(counts[a:b+1].max())) for a,b in groups(hot)]
        return cols(cyan),cols(orange)
    except Exception:
        return [],[]

def clear_phone(room):
    s=drv.st()
    if s.get('msg'):log('PHONE/MSG',repr(s.get('msg'))[:1400])
    clear_dialogue(room,35)

def cross(target_x=1050,max_seconds=180,stage_end=None):
    drv.attach();precise.focus();t0=time.time();moving=False;lastlog=0;lastp=None;still=0
    def move(on):
        nonlocal moving
        if on and not moving:precise.setdir(1,0);moving=True
        elif not on and moving:precise.rel();moving=False
    try:
        while time.time()-t0<max_seconds:
            s=drv.st();room=s.get('room_name');p=drv.pos()
            if room=='room_gameover':log('GAMEOVER');return False
            if room=='room_fastbattle' or (s.get('interact')==3 and room!='room_fire_core_laserfun'):
                move(False);log('FASTBATTLE enter hp',s.get('hp'),'pos',p)
                laserfast.dodge_colorwall(maxt=10)
                log('FASTBATTLE exit hp',drv.st().get('hp'),'room',drv.st().get('room_name'),'pos',drv.pos())
                continue
            if room!='room_fire_core_laserfun':
                log('ROOMCHANGE',room,p,'hp',s.get('hp'),'plot',s.get('plot'))
                return True
            if s.get('interact')==3:
                move(False);log('INTER3 hp',s.get('hp'),'pos',p)
                laserfast.dodge_colorwall(maxt=10)
                continue
            if s.get('dialogue') or s.get('interact') or s.get('choicer'):
                move(False);log('DIALOGUE at',p,'hp',s.get('hp'),'inter',s.get('interact'))
                clear_phone(room)
                log('DIALOGUE clear',drv.pos(),'hp',drv.st().get('hp'),'inter',drv.st().get('interact'))
                continue
            x,y=p if p[0] is not None else (None,None)
            if x is not None and x>=target_x:
                log('TARGET reached',p,'hp',s.get('hp'));return True
            if stage_end and x is not None and x>=stage_end:
                log('STAGE end',p,'hp',s.get('hp'));return True
            cyan,orange=scan_overworld()
            # Player is camera-centered at original x320 through the long bridge.
            px=320.0
            bd=min([abs(c-px) for c,a,b,m in cyan] or [999.0])
            od=min([abs(c-px) for c,a,b,m in orange] or [999.0])
            # Orange close: move no matter what. Blue close: stop. Otherwise move.
            # Thresholds are generous because at full speed the character covers
            # roughly 3-4 original screen px per input/capture frame.
            if od<26 and od<bd+8:
                go=True;why='orange'
            elif bd<38:
                go=False;why='bluefreez'
            else:
                go=True;why='clear'
            move(go)
            now=time.time()
            if now-lastlog>.35:
                log('lx',p,'hp',s.get('hp'),'go',go,why,'bd',round(bd,1),'od',round(od,1),'C',cyan[:8],'O',orange[:5],'inter',s.get('interact'))
                lastlog=now
            if p==lastp:still+=1
            else:still=0;lastp=p
            if still>180:
                log('STUCK',p,'hp',s.get('hp'),'bd',bd,'od',od);return False
            time.sleep(.025)
    finally:
        move(False);precise.rel()

if __name__=='__main__':
    import sys
    target=float(sys.argv[1]) if len(sys.argv)>1 else 1050
    stage=float(sys.argv[2]) if len(sys.argv)>2 else 0
    print('RESULT',cross(target,stage_end=stage),drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'kills',drv.st().get('kills'),flush=True)
