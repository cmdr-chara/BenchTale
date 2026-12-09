"""Dogi battle helpers, tuned from observed harness mechanics."""
import sys,math,json
sys.path.insert(0,'runs/devin_swe1')
from stepper import step,tap,clean_msg,save
import battlectl,toriel_smart2 as smart

# Input is held four frames during bullet phase. Release/repress overhead is
# unavoidable, but this gives the soul enough real motion per decision.
CARD_MOVE=10.0
DIAG_MOVE=7.2

def raw_bullets(st):
    bl=st.get('blt')
    if not isinstance(bl,list): return []
    out=[]
    for x,y in bl:
        x=float(x);y=float(y)
        if 200<=x<=440 and 175<=y<=410: out.append((x,y))
    return out

def choose_dodge_dogi(st,tracks):
    sx=float(st.get('soul_x') or 320);sy=float(st.get('soul_y') or 295)
    xmin,xmax,ymin,ymax=235,405,205,390
    best=None
    for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
        if dx and dy: mx,my=dx*DIAG_MOVE,dy*DIAG_MOVE
        else: mx,my=dx*CARD_MOVE,dy*CARD_MOVE
        rx,ry=sx+mx,sy+my
        nx=min(xmax-8,max(xmin+8,rx));ny=min(ymax-8,max(ymin+8,ry))
        risk=0.0;mind=999.0
        # hard wall penalty: being unable to realize the motion distorts planning
        risk+=45*(abs(nx-rx)+abs(ny-ry))/max(1.0,CARD_MOVE)
        for t in tracks:
            bx,by,vx,vy=t['x'],t['y'],t.get('vx',0),t.get('vy',0)
            # sample the next ~36 frames; axes are large, so use wide clearance
            for h,w in ((0,5.0),(3,4.5),(6,4.0),(9,3.5),(12,3.0),(16,2.4),(20,1.8),(25,1.3),(30,0.9),(36,0.55)):
                px=bx+vx*h;py=by+vy*h
                d=math.hypot(nx-px,ny-py)
                if h==0:mind=min(mind,d)
                if d<86:risk+=(86-d)*w
                if d<64:risk+=130*w
                if d<48:risk+=260*w
        # weak centering prior; do not hug walls unless danger demands it
        risk+=abs(nx-320)*0.035+abs(ny-300)*0.055
        if nx<xmin+16 or nx>xmax-16 or ny<ymin+14 or ny>ymax-14:risk+=18
        # prefer not to jitter when equally safe
        if dx==0 and dy==0:risk-=0.6
        score=-risk+min(mind,70)*0.20
        if best is None or score>best[0]:best=(score,dx,dy,nx,ny,mind,risk)
    return best

def dodge_turn(env,obs,label,logpath=None,shotprefix=None,verbose=True,maxit=380):
    tracker=smart.Tracker();lastframe=None;lasthp=obs['state'].get('hp');shot=False
    fout=open(logpath,'w') if logpath else None
    for i in range(maxit):
        st=obs['state']
        if not st.get('in_battle'):
            if fout:fout.close()
            return obs,'ended'
        hp=st.get('hp');sx,st_y=st.get('soul_x'),st.get('soul_y');cur=raw_bullets(st);frame=st.get('frame')
        if hp!=lasthp and verbose:
            print(label,'HPCHANGE',lasthp,'->',hp,'iter',i,'soul',sx,st_y,'blt',cur,flush=True);lasthp=hp
        if battlectl.in_main_menu(st):
            if fout:fout.close()
            if verbose:print(label,'mainmenu',i,'hp',hp,'head',repr(clean_msg(st.get('msg','')).split('|||')[0][:160]),flush=True)
            return obs,'menu'
        inbox=sx is not None and st_y is not None and 220<=sx<=425 and 190<=st_y<=400
        if cur or inbox:
            if fout and cur:
                fout.write(json.dumps({'i':i,'frame':frame,'soul':[sx,st_y],'hp':hp,'blt':cur})+'\n');fout.flush()
            if cur and not shot and shotprefix and len(cur)>=1:
                save(obs,shotprefix);shot=True
            dt=max(2,min(10,(frame or 0)-(lastframe or (frame or 0)-7)))
            tracks=tracker.update(cur,dt) if cur else []
            if cur:
                score,dx,dy,nx,ny,mind,risk=choose_dodge_dogi(st,tracks)
                keys={}
                if dx>0:keys['right']=True
                elif dx<0:keys['left']=True
                if dy>0:keys['down']=True
                elif dy<0:keys['up']=True
                if verbose and i%10==0:print(label,'dg',i,'soul',sx,st_y,'dir',dx,dy,'mind',round(mind,1),'risk',round(risk,1),'n',len(cur),flush=True)
                obs,*_=step(env,keys,4 if keys else 1)
            else:
                obs,*_=step(env,{},1)
            lastframe=frame
            continue
        tracker=smart.Tracker();lastframe=None
        # negative/offscreen soul means battle text is up; z advances completed lines
        if sx is not None and sx<0:
            if i%3==0:obs,*_=tap(env,'z',2)
            else:obs,*_=step(env,{},2)
        else:
            obs,*_=step(env,{},2)
    if fout:fout.close()
    return obs,'loop'

def select_grid(env,obs,col,row):
    tx=64 if col==0 else 324;ty=278+31*row
    for _ in range(7):
        st=obs['state'];sx,sy=st.get('soul_x'),st.get('soul_y')
        if sx is None or (abs(sx-tx)<30 and abs(sy-ty)<20):break
        if sx<tx-20:obs,*_=step(env,{'right':True},2)
        elif sx>tx+20:obs,*_=step(env,{'left':True},2)
        elif sy<ty-10:obs,*_=step(env,{'down':True},2)
        elif sy>ty+10:obs,*_=step(env,{'up':True},2)
        else:break
    obs,*_=tap(env,'z',2)
    return obs

def act_on_dog(env,obs,dog_index,act_col,act_row,label):
    obs,ok=battlectl.open_main(env,obs,1)
    print(label,'openact',ok,'soul',obs['state'].get('soul_x'),obs['state'].get('soul_y'),flush=True)
    # target list: first dog at upper row, second below
    if dog_index:
        obs,*_=step(env,{'down':True},2)
    obs,*_=tap(env,'z',2)
    print(label,'target head',repr(clean_msg(obs['state'].get('msg','')).split('|||')[0][:120]),flush=True)
    obs=select_grid(env,obs,act_col,act_row)
    print(label,'act head',repr(clean_msg(obs['state'].get('msg','')).split('|||')[0][:220]),flush=True)
    return obs
