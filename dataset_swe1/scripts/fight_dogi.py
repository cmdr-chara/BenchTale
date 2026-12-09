"""Full Dogi pacifist fight, post-restart. OS-key menus + smart dodging."""
import sys,math,time,json
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,save,clean_msg
from osmenu import os_tap,os_main_index
import toriel_smart2 as smart

CARD_MOVE=10.0;DIAG_MOVE=7.2

def raw_bullets(st):
    bl=st.get('blt')
    if not isinstance(bl,list):return []
    out=[]
    for x,y in bl:
        x=float(x);y=float(y)
        if 200<=x<=440 and 175<=y<=410:out.append((x,y))
    return out

def choose_dodge(st,tracks):
    sx=float(st.get('soul_x') or 320);sy=float(st.get('soul_y') or 295)
    xmin,xmax,ymin,ymax=235,405,205,390
    best=None
    for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
        if dx and dy:mx,my=dx*DIAG_MOVE,dy*DIAG_MOVE
        else:mx,my=dx*CARD_MOVE,dy*CARD_MOVE
        rx,ry=sx+mx,sy+my
        nx=min(xmax-8,max(xmin+8,rx));ny=min(ymax-8,max(ymin+8,ry))
        risk=0.0;mind=999.0
        risk+=45*(abs(nx-rx)+abs(ny-ry))/max(1.0,CARD_MOVE)
        for t in tracks:
            bx,by,vx,vy=t['x'],t['y'],t.get('vx',0),t.get('vy',0)
            for h,w in ((0,5.0),(3,4.5),(6,4.0),(9,3.5),(12,3.0),(16,2.4),(20,1.8),(25,1.3),(30,0.9),(36,0.55)):
                px=bx+vx*h;py=by+vy*h
                d=math.hypot(nx-px,ny-py)
                if h==0:mind=min(mind,d)
                if d<86:risk+=(86-d)*w
                if d<64:risk+=130*w
                if d<48:risk+=260*w
        risk+=abs(nx-320)*0.035+abs(ny-300)*0.055
        if nx<xmin+16 or nx>xmax-16 or ny<ymin+14 or ny>ymax-14:risk+=18
        if dx==0 and dy==0:risk-=0.6
        score=-risk+min(mind,70)*0.20
        if best is None or score>best[0]:best=(score,dx,dy)
    return best

def in_menu(st):return st.get('soul_y')==446
def in_box(st):
    sx,sy=st.get('soul_x'),st.get('soul_y')
    return sx is not None and sy is not None and 200<=sx<=430 and 190<=sy<=410

def enemy_turn(env,obs,mode,label):
    """Survive one enemy turn. mode: 'dodge'|'still'|'adaptive'. Returns obs,endhp."""
    tracker=smart.Tracker();lastframe=None
    hp0=obs['state'].get('hp');curmode=mode
    for i in range(400):
        st=obs['state']
        if not st.get('in_battle'):return obs,'ended'
        if in_menu(st):
            print(label,'back to menu i',i,'hp',st.get('hp'),flush=True)
            return obs,'menu'
        sx,sy=st.get('soul_x'),st.get('soul_y');bl=raw_bullets(st);frame=st.get('frame')
        if in_box(st) or bl:
            if curmode=='adaptive':
                hp=st.get('hp')
                curmode='still' if hp==hp0 else 'dodge'
            if curmode=='dodge' and bl:
                dt=max(2,min(10,(frame or 0)-(lastframe or (frame or 0)-7)))
                tracks=tracker.update(bl,dt)
                if tracks:
                    score,dx,dy=choose_dodge(st,tracks)
                    keys={}
                    if dx>0:keys['right']=True
                    elif dx<0:keys['left']=True
                    if dy>0:keys['down']=True
                    elif dy<0:keys['up']=True
                    obs,*_=step(env,keys,4 if keys else 1)
                else:
                    obs,*_=step(env,{},1)
                lastframe=frame
            else:
                obs,*_=step(env,{},2)
                if bl:lastframe=frame
                if bl and curmode=='dodge':
                    dt=max(2,min(10,(frame or 0)-(lastframe or (frame or 0)-7)))
                    tracker.update(bl,dt)
            if i%40==0:print(label,'i',i,'mode',curmode,'hp',st.get('hp'),'soul',sx,sy,'blt',len(bl),flush=True)
            continue
        if sx is not None and sx<0:
            if i%3==0:obs,*_=tap(env,'z',2)
            else:obs,*_=step(env,{},2)
        else:
            obs,*_=step(env,{},2)
    return obs,'loop'

def nav_grid(env,obs,tx,ty):
    """Navigate any battle submenu grid to target soul position with OS taps."""
    for _ in range(10):
        st=env.ipc.wait_state();obs=env._obs(st)
        sx,sy=st.get('soul_x'),st.get('soul_y')
        if sx is None:return obs,False
        if abs(sx-tx)<20 and abs(sy-ty)<15:return obs,True
        if sx<tx-15:os_tap(env,'right')
        elif sx>tx+15:os_tap(env,'left')
        elif sy<ty-8:os_tap(env,'down')
        elif sy>ty+8:os_tap(env,'up')
        else:return obs,True
    return obs,False

def do_act(env,obs,dog,actxy,label):
    """dog: 0=Dogamy 1=Dogaressa. actxy: soul target in act grid."""
    # wait for main menu
    for _ in range(60):
        st=obs['state']
        if in_menu(st):break
        sx=st.get('soul_x')
        if sx is not None and sx<0:
            obs,*_=tap(env,'z',2)
        else:
            obs,*_=step(env,{},2)
    obs,ok=os_main_index(env,obs,1)  # ACT
    print(label,'act cursor',ok,flush=True)
    obs,*_=tap(env,'z',2)
    obs,*_=step(env,{},8)
    # target select
    if dog==1:
        os_tap(env,'down')
        st=env.ipc.wait_state();obs=env._obs(st)
    obs,*_=tap(env,'z',2)
    obs,*_=step(env,{},8)
    # act grid
    obs,ok2=nav_grid(env,obs,*actxy)
    print(label,'grid nav',ok2,'soul',obs['state'].get('soul_x'),obs['state'].get('soul_y'),flush=True)
    obs,*_=tap(env,'z',2)
    obs,*_=step(env,{},10)
    print(label,'act result',repr(clean_msg(obs['state'].get('msg','')).split('|||')[0][:130]),flush=True)
    return obs

# grid positions
CHECK=(64,278);PET=(324,278);RESNIFF=(64,310);ROLL=(324,310)
