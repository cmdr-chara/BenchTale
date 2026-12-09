import sys,time,math,traceback
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
import numpy as np
from undertale_bench.ipc import _os_key,_focus_game

drv.attach()
logf=open('runs/devin_swe1/muffet_cv_log.txt','a',encoding='utf-8')
def log(*a):
    print(*a,flush=True);print(*a,file=logf,flush=True)

def tap(k,hold=.05,post=.035):
    _focus_game();_os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(post)

hdir=None
def set_hdir(d):
    global hdir
    if d==hdir:return
    _focus_game()
    for k in ('left','right'):
        if k!=d:_os_key(k,False)
    hdir=d
    if d:_os_key(d,True)

def cleanup():
    for k in ('left','right','up','down'):
        try:_os_key(k,False)
        except Exception:pass

def pressz():tap('z',.055,.07)

def obs():
    return drv.env._obs(drv.env.ipc.read_state() or drv.env.ipc.wait_state(timeout=5))

def purple_soul(sc):
    r,g,b=sc[:,:,0],sc[:,:,1],sc[:,:,2]
    # exact bright magenta heart; restrict to battle-box region to avoid overworld/menu noise
    mask=(r>170)&(g<115)&(b>150)&(np.abs(r.astype(int)-b.astype(int))<95)
    mask[:220,:]=False;mask[420:,:]=False;mask[:,:150]=False;mask[:,500:]=False
    ys,xs=np.where(mask)
    if len(xs)<12:return None
    # bright heart is one compact blob; median is robust to a few stray pixels
    return float(np.median(xs)),float(np.median(ys)),len(xs)

def purple_lines(sc):
    # dark purple web lines are nearly exactly (128,0,128); scan the central box
    r,g,b=sc[:,:,0],sc[:,:,1],sc[:,:,2]
    mask=(r>80)&(r<170)&(g<55)&(b>80)&(b<170)
    mask[:220,:]=False;mask[420:,:]=False;mask[:,:190]=False;mask[:,450:]=False
    counts=mask.sum(axis=1)
    rows=np.where(counts>45)[0]
    if len(rows)==0:return []
    groups=[];start=prev=int(rows[0])
    for rr in rows[1:]:
        rr=int(rr)
        if rr<=prev+1:prev=rr
        else:groups.append((start,prev));start=prev=rr
    groups.append((start,prev))
    return [float((a+b)/2) for a,b in groups]

def bullets(st):
    out=[]
    for bb in st.get('blt') or []:
        try:
            x=float(bb[0]);y=float(bb[1]);sp=float(bb[2])/10.0 if len(bb)>2 else 0.0
            direc=math.radians(float(bb[3]) if len(bb)>3 else 0.0)
            vx=math.cos(direc)*sp;vy=-math.sin(direc)*sp
            out.append((x,y,vx,vy))
        except Exception:pass
    return out

def evaluate(sx,sy,lanes,bl):
    cur=min(range(len(lanes)),key=lambda i:abs(sy-lanes[i]))
    xmid=320.0
    laneinfo=[]
    for ly in lanes:
        incoming=[];closecount=0
        for bx,by,vx,vy in bl:
            if abs(by-ly)<10:
                eta=999.0
                if vx>0.2 and bx<sx+18:eta=(sx-bx)/vx/30.0
                elif vx<-0.2 and bx>sx-18:eta=(bx-sx)/(-vx)/30.0
                elif abs(bx-sx)<24:eta=0.0
                if eta<1.5:incoming.append(eta)
                if abs(bx-sx)<75:closecount+=1
        laneinfo.append((incoming,closecount))
    def lanesort(i):
        inc,cc=laneinfo[i]
        if not inc:return (0,cc)
        # lanes with no near-term collision are best; then fewer bullets; then later ETA
        return (min(inc),cc,len(inc))
    # Actually smaller minimum eta is worse, so build explicit scores
    scores=[]
    for i,(inc,cc) in enumerate(laneinfo):
        near=[e for e in inc if e<0.85]
        if inc:score=-min(inc)*80 - len(near)*45 - cc*8
        else:score=100-cc*3
        scores.append(score)
    best=max(range(len(lanes)),key=lambda i:scores[i])
    # choose horizontal target on current lane, using predicted bullet positions
    ly=lanes[cur]
    cands=[232,260,288,320,352,380,408]
    bestx=320;bestscore=-1e9
    for cx in cands:
        score=-abs(cx-320)*0.25
        for bx,by,vx,vy in bl:
            dy=abs(by-ly)
            if dy>32:continue
            # sample several near-future times; horizontal lane bullets are the main threat
            worst=0
            for dt in (0.0,0.25,0.5,0.75):
                px=bx+vx*30*dt;py=by+vy*30*dt
                dx=abs(px-cx);dy2=abs(py-ly)
                if dy2<18:
                    if dx<22:worst+=120
                    elif dx<55:worst+=(55-dx)*1.8
            score-=worst
        if score>bestscore:bestscore=score;bestx=cx
    return cur,best,scores,bestx,laneinfo

def main(maxsec=280):
    log('\n=== MUFFET CV CONTROLLER START',time.time(),'===')
    cleanup();time.sleep(.1)
    t0=time.time();lastz=0;lastvert=0;lastlog=0;lasthp=None;spares=0;lastshot=0
    try:
      while time.time()-t0<maxsec:
        oo=obs();st=oo['state'];sc=oo['screen']
        if not st.get('in_battle'):
            log('OUT OF BATTLE room',st.get('room_name'),'pos',drv.pos(),'hp',st.get('hp'),'plot',st.get('plot'),'kills',st.get('kills'))
            return True
        hp=st.get('hp')
        if hp!=lasthp:log('HPCHANGE',lasthp,'->',hp,'t',round(time.time()-t0,2),'items',st.get('items_csv'));lasthp=hp
        msx,msy=st.get('soul_x'),st.get('soul_y')
        ps=purple_soul(sc);lines=purple_lines(sc);bl=bullets(st)
        now=time.time()
        # menu bottom row from memory heart cursor
        if msx is not None and msy is not None and abs(float(msy)-446)<3 and float(msx) in (40,193,353,508):
            set_hdir(None);msx=float(msx)
            if abs(msx-508)>5:
                tap('right' if msx<508 else 'left',.05,.08)
            elif now-lastz>.42:
                pressz();lastz=now
            time.sleep(.025);continue
        # submenu column: top row is spare around y278 in this battle
        if msx is not None and msy is not None and float(msx)<100 and float(msy)<420 and ps is None:
            set_hdir(None)
            if now-lastz>.40:
                if float(msy)>286:tap('up',.05,.08)
                else:pressz();spares+=1;log('SPAREPRESS',spares,'hp',hp) if spares%4==0 else None
                lastz=now
            time.sleep(.025);continue
        # purple wave/dialogue: visible purple heart + lines
        if ps is not None and len(lines)>=2:
            sx,sy,pc=ps
            cur,best,scores,tx,laneinfo=evaluate(sx,sy,lines,bl)
            ly=lines[cur]
            incoming=laneinfo[cur][0]
            soon=min(incoming) if incoming else 999
            if best!=cur and soon<0.78 and scores[best]>scores[cur]+15 and now-lastvert>.20:
                tap('down' if best>cur else 'up',.04,.02)
                lastvert=now
                log('LANE',cur,'->',best,'scores',[round(v,1) for v in scores],'soul',round(sx,1),round(sy,1),'soon',round(soon,2),'bl',len(bl))
            if sx<tx-5:set_hdir('right')
            elif sx>tx+5:set_hdir('left')
            else:set_hdir(None)
            if now-lastlog>.8:
                log('wave hp',hp,'soul',round(sx,1),round(sy,1),'lines',[round(v,1) for v in lines],'lane',cur,'best',best,'tx',tx,'bl',len(bl),'scores',[round(v,1) for v in scores],'soon',round(soon,2))
                lastlog=now
            if now-lastshot>12:
                drv.shot('runs/devin_swe1/muffet_cv_periodic.png');lastshot=now
            # no bullets means this is pre-wave dialogue; z advances it. Harmless in brief empty wave gaps.
            if not bl and now-lastz>.72:
                pressz();lastz=now
            time.sleep(.018);continue
        # transition/dialogue fallback
        set_hdir(None)
        if now-lastz>.75:
            pressz();lastz=now
        time.sleep(.04)
      log('TIMEOUT hp',drv.st().get('hp'))
      return False
    finally:
      cleanup();logf.close()

if __name__=='__main__':
    try:main()
    except Exception:
        traceback.print_exc();cleanup()
