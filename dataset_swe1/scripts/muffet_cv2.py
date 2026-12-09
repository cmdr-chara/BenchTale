import sys,time,math,traceback
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
import numpy as np
from undertale_bench import window
from undertale_bench.ipc import _os_key,_focus_game

drv.attach()
logf=open('runs/devin_swe1/muffet_cv2_log.txt','a',encoding='utf-8')
def log(*a):
    print(*a,flush=True);print(*a,file=logf,flush=True)

def tap(k,hold=.035,post=.025):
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

def pressz():tap('z',.11,.08)

def fastobs():
    st=drv.env.ipc.read_state() or drv.env.ipc.wait_state(timeout=5)
    sc=window.grab(drv.env._rect)
    return st,sc

def purple_soul(sc):
    r,g,b=sc[:,:,0],sc[:,:,1],sc[:,:,2]
    mask=(r>170)&(g<115)&(b>150)&(np.abs(r.astype(int)-b.astype(int))<95)
    mask[:220,:]=False;mask[420:,:]=False;mask[:,:150]=False;mask[:,500:]=False
    ys,xs=np.where(mask)
    if len(xs)<12:return None
    return float(np.median(xs)),float(np.median(ys)),len(xs)

def purple_lines(sc):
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
            direc=math.radians(float(bb[3]) if len(bb)>3 else 0.0);bc=int(bb[4]) if len(bb)>4 else 0
            vx=math.cos(direc)*sp;vy=-math.sin(direc)*sp
            # freshly spawned lane spiders may be caught during their one zero-velocity init frame
            if bc==10 and abs(vx)<.1 and abs(vy)<.1 and 60<x<580:vx=8.0 if x<320 else -8.0
            out.append((x,y,vx,vy,bc))
        except Exception:pass
    return out

def bullet_danger(cx,cy,b,horizon=1.05):
    bx,by,vx,vy,bc=b
    # perceptual collision radius: lane spiders are small, pastries/vertical spiders broader
    rad=22.0 if bc in (10,12) else 25.0
    if bc==10 and abs(cy-by)>18:return 0.0
    if bc!=10 and math.hypot(cx-bx,cy-by)>130:return 0.0
    worst=0.0;bestd=999.0;bestt=0.0
    steps=max(3,int(horizon/0.055))
    for i in range(steps+1):
        dt=horizon*i/steps
        px=bx+vx*30*dt;py=by+vy*30*dt
        d=math.hypot(px-cx,py-cy)
        if bc==10:d=abs(px-cx) if abs(py-cy)<18 else 999.0
        if d<bestd:bestd=d;bestt=dt
    if bestd<rad:
        worst=(rad-bestd)*16.0*(1.35-bestt/horizon)
    elif bestd<rad+28:
        worst=(rad+28-bestd)*0.9
    return worst

def evaluate(sx,sy,lanes,bl):
    cur=min(range(len(lanes)),key=lambda i:abs(sy-lanes[i]))
    cands=list(range(228,413,8))
    lanebest=[];lanescore=[];lanex=[]
    for li,ly in enumerate(lanes):
        bs=-1e9;bx=320
        for cx in cands:
            sc=-0.42*abs(cx-320)
            for b in bl:sc-=bullet_danger(cx,ly,b)
            if sc>bs:bs=sc;bx=cx
        lanebest.append(bs);lanex.append(bx)
    # prefer staying; changing lanes costs time and uncertainty
    adj=[lanebest[i]-18*abs(i-cur) for i in range(len(lanes))]
    best=max(range(len(lanes)),key=lambda i:adj[i])
    tx=lanex[cur]
    return cur,best,lanebest,adj,tx,lanex

def item_target_y(idx):return 278+32*idx

def main(maxsec=300):
    log('\n=== MUFFET CV2 START',time.time(),'===')
    cleanup();time.sleep(.08)
    t0=time.time();lastz=0;lastvert=0;lastlog=0;lasthp=None;spares=0;lastshot=0;vert_target=None
    item_stage=None;item_stage_t=0;heals_used=0;last_itemcount=None
    try:
      while time.time()-t0<maxsec:
        st,sc=fastobs()
        if not st.get('in_battle'):
            log('OUT OF BATTLE room',st.get('room_name'),'pos',drv.pos(),'hp',st.get('hp'),'plot',st.get('plot'),'kills',st.get('kills'))
            return st.get('room_name')!='room_gameover'
        hp=st.get('hp')
        items=[int(x) for x in str(st.get('items_csv','')).split(',') if x.strip().isdigit()]
        if hp!=lasthp:log('HPCHANGE',lasthp,'->',hp,'t',round(time.time()-t0,2),'items',items);lasthp=hp
        if last_itemcount is not None and len(items)<last_itemcount:
            item_stage=None;heals_used+=1;log('ITEMCONSUMED healcount',heals_used,'hp',hp,'items',items)
        last_itemcount=len(items)
        msx,msy=st.get('soul_x'),st.get('soul_y')
        ps=purple_soul(sc);lines=purple_lines(sc);bl=bullets(st);now=time.time()
        # bottom menu row
        if msx is not None and msy is not None and abs(float(msy)-446)<3 and float(msx) in (40,193,353,508):
            set_hdir(None);msx=float(msx)
            want_item=(hp is not None and hp<=14 and 39 in items and item_stage is None)
            target=353 if want_item else 508
            if abs(msx-target)>5:
                tap('right' if msx<target else 'left',.045,.055)
            elif now-lastz>.38:
                pressz();lastz=now
                if want_item:
                    item_stage='entered';item_stage_t=now;log('ITEMENTER hp',hp,'items',items)
                elif target==508:
                    spares+=1
                    if spares%5==0:log('MERCYENTER count',spares,'hp',hp)
            time.sleep(.015);continue
        # item submenu state machine: battle item menu is two columns; hotcat slot2 is DOWN once from slot0
        if item_stage in ('entered','downed','use') and msx is not None and msy is not None and float(msx)<120 and float(msy)<420:
            set_hdir(None)
            try:idx=items.index(39)
            except ValueError:idx=0;item_stage=None
            # two-column inventory layout: even slots left column, odd slots right column
            targetx=40 if idx%2==0 else 193
            targety=item_target_y(idx//2)
            if now-lastz>.32:
                if float(msy)<targety-4:tap('down',.045,.06)
                elif float(msy)>targety+4:tap('up',.045,.06)
                else:
                    pressz();item_stage='use';log('ITEMUSEPRESS idx',idx,'xy',msx,msy,'hp',hp)
                lastz=now
            time.sleep(.02);continue
        # submenu column (usually MERCY): top row spare around y278
        if item_stage is None and msx is not None and msy is not None and float(msx)<120 and float(msy)<420 and ps is None:
            set_hdir(None)
            if now-lastz>.38:
                if float(msy)>286:tap('up',.04,.055)
                else:
                    pressz();spares+=1
                    if spares%4==0:log('SPAREPRESS',spares,'hp',hp)
                lastz=now
            time.sleep(.02);continue
        # purple wave/dialogue
        if ps is not None and len(lines)>=2:
            sx,sy,pc=ps
            cur,best,lanebest,adj,tx,lanex=evaluate(sx,sy,lines,bl)
            if vert_target is not None:
                if abs(sy-lines[vert_target])<8:vert_target=None
            if vert_target is None and best!=cur and adj[best]>adj[cur]+62 and now-lastvert>.24:
                step=cur+(1 if best>cur else -1)
                tap('down' if step>cur else 'up',.03,.015)
                vert_target=step;lastvert=now
                log('LANE',cur,'->',step,'want',best,'adj',[round(v,1) for v in adj],'soul',round(sx,1),round(sy,1),'bl',[(round(b[0]),round(b[1]),round(b[2],1),round(b[3],1),b[4]) for b in bl[:8]])
            if sx<tx-4:set_hdir('right')
            elif sx>tx+4:set_hdir('left')
            else:set_hdir(None)
            if now-lastlog>.7:
                raw=[(round(b[0]),round(b[1]),round(b[2],1),round(b[3],1),b[4]) for b in bl[:8]]
                log('wave hp',hp,'soul',round(sx,1),round(sy,1),'lines',[round(v,1) for v in lines],'lane',cur,'best',best,'tx',tx,'bl',len(bl),'lb',[round(v,1) for v in lanebest],'raw',raw)
                lastlog=now
            if now-lastshot>10:
                drv.shot('runs/devin_swe1/muffet_cv2_periodic.png');lastshot=now
            if not bl and now-lastz>.68:
                pressz();lastz=now
            time.sleep(.008);continue
        set_hdir(None)
        if now-lastz>.65:
            pressz();lastz=now
        time.sleep(.03)
      log('TIMEOUT hp',drv.st().get('hp'))
      return False
    finally:
      cleanup();logf.close()

if __name__=='__main__':
    try:main()
    except Exception:
        traceback.print_exc();cleanup()
