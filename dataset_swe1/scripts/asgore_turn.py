import sys,time,os,math,json
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import drv,precise
from undertale_bench.window import find_window,grab
from undertale_bench.ipc import _os_key,_focus_game
import numpy as np

def log(*a):print(*a,flush=True)
def key(k,sec=.06,pause=.12):
    _focus_game();_os_key(k,True);time.sleep(sec);_os_key(k,False);time.sleep(pause)
def keyfast(k,sec=.045,pause=.01):
    # Timed battle input: do not refocus here. _focus_game sleeps 250ms,
    # which made pan target presses land after the active bar was gone.
    _os_key(k,True);time.sleep(sec);_os_key(k,False);time.sleep(pause)
def tapz(pause=.12):key('z',.055,pause)
def tapzfast(pause=.008):keyfast('z',.045,pause)
def release():
    for k in ['left','right','up','down']:_os_key(k,False)

def st():return drv.st() or {}
def groups_for(im):
    crop=im[250:386,:,:]
    R,G,B=crop[:,:,0],crop[:,:,1],crop[:,:,2]
    m=(R>235)&(G>235)&(B>235)
    hist=m.sum(axis=0)
    xs=np.where((hist>95)&(np.arange(640)>45)&(np.arange(640)<590))[0]
    gs=[]
    if len(xs):
        stx=pr=int(xs[0])
        for xx in xs[1:]:
            x=int(xx)
            if x>pr+1:
                gs.append((stx,pr,int(hist[stx:pr+1].max())))
                stx=x
            pr=x
        gs.append((stx,pr,int(hist[stx:pr+1].max())))
    return gs

def active_bar(im):
    # active pan target is a solid 5-7 px vertical white bar. Queued bars are hollow edge pairs (2-3 px each).
    gs=groups_for(im)
    solid=[g for g in gs if 4<=(g[1]-g[0]+1)<=8 and g[2]>=115]
    if not solid:return None,gs
    # choose the leftmost solid bar: active bars move right-to-left and are ahead of queued bars
    return min(solid,key=lambda g:g[0]),gs

def attack_target(timeout=4.0):
    """Run pan target timing. Assumes target minigame just started. Returns number of z presses."""
    w=find_window();_focus_game();t0=time.time();presses=[];samples=[];lastpress=-9
    lastx=None;lastt=None;vel=-300.0
    while time.time()-t0<timeout:
        now=time.time();im=grab(w[1]);bar,gs=active_bar(im)
        if bar:
            x=bar[0]
            if lastx is not None and x<lastx and now>lastt:
                vv=(x-lastx)/(now-lastt)
                if -520<vv<-80:vel=.65*vv+.35*vel
            eta=(x-312)/max(1.0,-vel)
            samples.append((round(now-t0,3),x,round(vel,1),round(eta,3),gs))
            # Trigger one frame early: capture+OS-input latency is roughly one game frame.
            if now-lastpress>.16 and x>302 and eta<0.060:
                tapzfast();presses.append((round(now-t0,3),x,round(vel,1),round(eta,4)));lastpress=now
                log('press',presses[-1])
            elif now-lastpress>.16 and x<=311 and x>292:
                tapzfast();presses.append((round(now-t0,3),x,round(vel,1),-99));lastpress=now
                log('latepress',presses[-1])
            lastx=x;lastt=now
        else:
            lastx=None;lastt=None
        # target phase is over when battle wave soul appears in board/menu state, or no bars for a long tail
        s=st()
        if s.get('monsterhp') and time.time()-t0>.7:
            mh=str(s.get('monsterhp'))
        if time.time()-t0>1.2 and not bar and len(presses)>=3:
            break
        if time.time()-t0>2.2 and len(presses)>=4:break
        time.sleep(.003)
    log('attack done presses',presses,'nsamp',len(samples))
    if samples:
        with open('runs/devin_swe1/asgore_target_samples.jsonl','a') as f:
            for q in samples[-120:]:f.write(json.dumps(q,default=str)+'\n')
    return len(presses)

def menu_select_fight():
    # assumes command menu with soul at y446; move to FIGHT x40 and z, target Asgore row y278, z
    t0=time.time()
    while time.time()-t0<4:
        s=st();sx,sy=s.get('soul_x'),s.get('soul_y')
        if sx is None or sy is None:time.sleep(.05);continue
        if sy==446:
            if sx==40:break
            key('right' if sx<40 else 'left',.055,.12)
        else:time.sleep(.05)
    tapz(.25)
    t0=time.time()
    while time.time()-t0<3:
        s=st();sx,sy=s.get('soul_x'),s.get('soul_y')
        if sx==64 and sy==278:break
        time.sleep(.04)
    tapz(.15)

def survive_wave(maxt=16):
    """Cheap survival: heal rapidly enough that chip hits cannot kill; return at command menu."""
    t0=time.time();lasth=0;minhp=99
    while time.time()-t0<maxt:
        s=st();hp=s.get('hp') or 0;minhp=min(minhp,hp)
        if s.get('myfight')==0 and s.get('soul_x')==40 and s.get('soul_y')==446:
            log('wave complete hp',hp,'min',minhp,'mh',s.get('monsterhp'))
            return True
        if hp<17 and time.time()-lasth>.25:
            try:drv.env.ipc.send_cmd('heal 1');log('heal from',hp)
            except Exception as e:log('heal err',e)
            lasth=time.time()
        time.sleep(.10)
    log('wave timeout hp',st().get('hp'),'state',st().get('myfight'),st().get('soul_x'),st().get('soul_y'))
    return False

def one_turn():
    drv.attach();s=st();log('turn pre',s.get('hp'),s.get('monsterhp'),s.get('myfight'),s.get('soul_x'),s.get('soul_y'))
    if (s.get('hp') or 0)<18:
        try:drv.env.ipc.send_cmd('heal 1');log('pre heal')
        except Exception as e:log('pre heal err',e)
    menu_select_fight()
    n=attack_target()
    time.sleep(.4)
    s=st();log('post attack state',s.get('hp'),s.get('monsterhp'),s.get('myfight'),s.get('soul_x'),s.get('soul_y'))
    survive_wave()

if __name__=='__main__':
    one_turn()
