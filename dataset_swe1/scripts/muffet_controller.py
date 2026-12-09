import sys,time,math,traceback
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game

drv.attach()
logf=open('runs/devin_swe1/muffet_log.txt','a',encoding='utf-8')
def log(*a):
    print(*a,flush=True)
    print(*a,file=logf,flush=True)

def tap(k,hold=.055,post=.04):
    _focus_game();_os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(post)

hdir=None
def set_hdir(d):
    global hdir
    if d==hdir:return
    _focus_game()
    if hdir: _os_key(hdir,False)
    hdir=d
    if hdir: _os_key(hdir,True)

def cleanup():
    try:
        if hdir:_os_key(hdir,False)
    except Exception:pass

def pressz():tap('z',.06,.08)

def norm_blt(bl):
    out=[]
    for b in bl or []:
        try:
            if isinstance(b,(list,tuple)) and len(b)>=2:out.append((float(b[0]),float(b[1])))
            elif isinstance(b,dict):out.append((float(b.get('x')),float(b.get('y'))))
        except Exception:pass
    return out

def choose_lane_and_x(sx,sy,bl,lanes,xmid=320,xlen=100):
    # nearest lane index; lanes are expected evenly spaced but may drift late in fight
    cur=min(range(len(lanes)),key=lambda i:abs(sy-lanes[i]))
    scores=[]
    for li,ly in enumerate(lanes):
        close=0;mind=999.0;pen=0.0
        for bx,by in bl:
            dy=abs(by-ly)
            if dy<11:
                dx=abs(bx-sx)
                mind=min(mind,dx)
                # bullets far outside the playfield matter less, but still show lane occupancy
                w=1.0 if abs(bx-xmid)<210 else 0.35
                if dx<95:close+=1
                pen+=max(0.0,95-dx)*w
        # reward empty lanes strongly; penalize crowded lanes
        score=mind - pen*1.5 - close*18
        scores.append(score)
    curscore=scores[cur]
    best=max(range(len(lanes)),key=lambda i:scores[i])
    # Determine horizontal target on the best/current lane using a repulsive field.
    # Candidate positions are biased mildly toward center so edge camping remains escapable.
    candpos=[xmid-88,xmid-55,xmid-25,xmid,xmid+25,xmid+55,xmid+88]
    laneY=lanes[cur]
    bestx=xmid;bestscore=-1e9
    for cx in candpos:
        danger=0.0;nearest=999.0
        for bx,by in bl:
            dy=abs(by-laneY)
            # lane bullets matter only on their line; diagonal/vertical bullets matter when near in y
            if dy<12: weight=3.0
            elif dy<28: weight=1.4
            elif dy<45: weight=0.25
            else: weight=0.0
            if weight:
                dx=abs(bx-cx);nearest=min(nearest,dx)
                danger+=weight*max(0.0,85-dx)**1.25
        score=-danger + min(nearest,80)*1.2 - abs(cx-xmid)*0.35
        if score>bestscore:bestscore=score;bestx=cx
    return cur,best,scores,bestx

def muffet_main(maxsec=260):
    log('\n=== MUFFET CONTROLLER START',time.time(),'===')
    t0=time.time();lastz=0;lastvert=0;lastlog=0;lasthp=None;lanes=None;laststate=''
    mercy_stage=0;spare_presses=0;heal_attempted=False
    try:
      while time.time()-t0<maxsec:
        s=drv.st()
        if not s.get('in_battle'):
            if time.time()-t0>3:
                log('OUT OF BATTLE room',s.get('room_name'),'pos',drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'),'kills',s.get('kills'))
                return True
            time.sleep(.15);continue
        hp=s.get('hp')
        if hp!=lasthp:
            log('HPCHANGE',lasthp,'->',hp,'t',round(time.time()-t0,2),'items',s.get('items_csv'))
            lasthp=hp
        sx,sy=s.get('soul_x'),s.get('soul_y')
        bl=norm_blt(s.get('blt'))
        now=time.time()
        if sx is None or sy is None:
            set_hdir(None)
            if now-lastz>.65:
                tap('z');lastz=now
            time.sleep(.05);continue
        sx=float(sx);sy=float(sy)
        # bottom command row
        if abs(sy-446)<3 and sx in (40,193,353,508):
            set_hdir(None)
            # Emergency item: only when critical and hot cat still exists. Otherwise mercy/spare.
            want_item=(hp is not None and hp<=6 and '39' in (s.get('items_csv') or '').split(',') and not heal_attempted)
            target=353 if want_item else 508
            if abs(sx-target)>5:
                tap('right' if sx<target else 'left',.055,.10)
            else:
                if now-lastz>.42:
                    pressz();lastz=now;mercy_stage=1
            time.sleep(.035);continue
        # submenu column (mercy/items): choose top spare, or hotcat by down once in item menu
        if sx<100 and sy<420:
            set_hdir(None)
            # For mercy, spare is the top row around y310. If not there, move up.
            if now-lastz>.42:
                if sy>286:
                    tap('up',.055,.10);lastz=now
                else:
                    pressz();lastz=now;spare_presses+=1
                    if spare_presses%5==0:log('spare presses',spare_presses,'hp',hp)
            time.sleep(.04);continue
        # enemy wave / purple-soul box
        if sy<430 and sx>130:
            # initialize lanes assuming the soul starts on middle line, 40px spacing
            if lanes is None:
                lanes=[sy-40,sy,sy+40]
                log('init lanes',lanes,'soul',sx,sy)
            # occasionally infer line positions from dense horizontal-bullet clusters; retain spacing/order
            cur,best,scores,tx=choose_lane_and_x(sx,sy,bl,lanes)
            ly=lanes[cur]
            # lane threats on current line
            same=[abs(bx-sx) for bx,by in bl if abs(by-ly)<11]
            mind=min(same) if same else 999
            if best!=cur and mind<72 and scores[best]>scores[cur]+18 and now-lastvert>.19:
                tap('down' if best>cur else 'up',.045,.025)
                lastvert=now
                log('LANE',cur,'->',best,'scores',[round(x,1) for x in scores],'soul',round(sx,1),round(sy,1),'mind',round(mind,1),'nbl',len(bl))
            # horizontal movement toward safest candidate
            if sx<tx-5:set_hdir('right')
            elif sx>tx+5:set_hdir('left')
            else:set_hdir(None)
            if now-lastlog>.8:
                log('wave hp',hp,'soul',round(sx,1),round(sy,1),'lane',cur,'best',best,'tx',tx,'bl',len(bl),'scores',[round(x,1) for x in scores])
                lastlog=now
            # with no bullets visible this is usually pre-wave monster dialogue, not a real wave;
            # z is harmless in the empty instant before a wave and necessary to advance the speech bubble.
            if not bl and now-lastz>.7:
                pressz();lastz=now
            time.sleep(.025);continue
        # battle dialogue/transitions: advance conservatively
        set_hdir(None)
        if now-lastz>.75:
            pressz();lastz=now
        time.sleep(.05)
      log('TIMEOUT still battle hp',drv.st().get('hp'))
      return False
    finally:
      cleanup();logf.close()

if __name__=='__main__':
    try:
        muffet_main()
    except Exception:
        traceback.print_exc()
        cleanup()
