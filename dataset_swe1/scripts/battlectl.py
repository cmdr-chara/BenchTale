"""Battle-control helpers built only from live harness observations."""
import re, math
from stepper import step, tap, move

MAIN_X=[40,193,353,508]
MAIN_NAMES=['fight','act','item','mercy']

def parse_menu_items(msg):
    head=str(msg or '').split('|||')[0]
    items=[]
    for seg in head.split('*')[1:]:
        seg=seg.split('&')[0].split('\n')[0]
        seg=re.sub(r'\[A-Za-z]\d?','',seg)
        label=' '.join(seg.strip().split())
        if label: items.append(label)
    return items

def ensure_main(env,obs):
    st=obs['state']
    # submenu hearts are high in the text box; main-menu hearts are y446
    sy=st.get('soul_y')
    if sy is not None and 0<sy<400:
        obs,*_=step(env,{'x':True},3)
    return obs

def goto_main(env,obs,index):
    target=MAIN_X[index]
    for _ in range(8):
        st=obs['state']; sx=st.get('soul_x'); sy=st.get('soul_y')
        if sx is None or sx<0: return obs,False
        if sy is not None and sy<400: return obs,False
        cur=min(range(4),key=lambda i:abs(MAIN_X[i]-sx))
        if cur==index or abs(sx-target)<20: return obs,True
        fwd=(index-cur)%4; back=(cur-index)%4
        d='right' if fwd<=back else 'left'
        obs,*_=step(env,{d:True},2)
    return obs,False

def open_main(env,obs,index,retries=2):
    for _ in range(retries):
        obs=ensure_main(env,obs)
        obs,ok=goto_main(env,obs,index)
        if not ok: continue
        obs,*_=tap(env,'z',3)
        return obs,True
    return obs,False

def open_mercy(env,obs):
    for _ in range(2):
        obs,ok=open_main(env,obs,3)
        st=obs['state']; head=str(st.get('msg','')).split('|||')[0]
        if 'Spare' in head and 'Flee' in head:
            return obs,True
    return obs,False

def choose_spare(env,obs):
    obs,ok=open_mercy(env,obs)
    if not ok: return obs,False,'no-mercy-menu'
    raw=str(obs['state'].get('msg','')).split('|||')[0]
    yellow=('\Y' in raw.split('* Spare')[0]) or ('\Y' in raw and raw.find('\Y')<raw.find('* Spare'))
    if yellow:
        obs,*_=tap(env,'z',3)
        return obs,True,'spare'
    # otherwise flee: cursor begins on Spare, one down reaches Flee
    obs,*_=step(env,{'down':True},2)
    obs,*_=tap(env,'z',3)
    return obs,True,'flee'

def open_act_menu(env,obs):
    obs,ok=open_main(env,obs,1)
    if not ok: return obs,False
    st=obs['state']; head=str(st.get('msg','')).split('|||')[0]
    # if this is enemy target selection, confirm the first/only enemy
    if not any(x in head for x in ['Check','Talk','Compliment','Console','Flirt','Threat','Pick On','Dinner','Devour','Flex','Mystify','Clean','Hum','Pray','Distract','Smile','Laugh','Cry','Slime']):
        obs,*_=tap(env,'z',3)
    return obs,True

def select_act(env,obs,preferred):
    """preferred: ordered substrings. Returns selected label or None."""
    obs,ok=open_act_menu(env,obs)
    if not ok: return obs,None
    st=obs['state']; head=str(st.get('msg','')).split('|||')[0]
    items=parse_menu_items(head)
    items=[x.strip() for x in items if x.strip()]
    if not items: return obs,None
    pick=None
    for want in preferred:
        for it in items:
            if want.lower() in it.lower(): pick=it; break
        if pick: break
    if pick is None: pick=items[min(1,len(items)-1)]
    idx=items.index(pick)
    # GameMaker battle ACT grid is two columns, row-major; starts at item 0.
    # observed positions: x64 col0, x224 col1, y278 row0, y309 row1.
    tx=64 if idx%2==0 else 324
    ty=278+(idx//2)*31
    for _ in range(4):
        st=obs['state']; sx=st.get('soul_x'); sy=st.get('soul_y')
        if sx is None or sy is None: break
        if abs(sx-tx)<25 and abs(sy-ty)<20: break
        if sx<tx-20: obs,*_=step(env,{'right':True},2)
        elif sx>tx+20: obs,*_=step(env,{'left':True},2)
        elif sy<ty-15: obs,*_=step(env,{'down':True},2)
        elif sy>ty+15: obs,*_=step(env,{'up':True},2)
        else: break
    obs,*_=tap(env,'z',3)
    return obs,pick

def parse_bullets(st):
    out=[]
    s=st.get('bullets')
    if isinstance(s,str) and s:
        vals=[]
        for x in s.replace(';','|').split('|'):
            try: vals.append(float(x))
            except: pass
        out=[(vals[i],vals[i+1]) for i in range(0,len(vals)-1,2)]
    elif isinstance(st.get('blt'),list):
        out=[(float(a),float(b)) for a,b in st.get('blt')]
    return out

def estimate_velocities(cur,prev):
    if not prev: return [(0.0,0.0)]*len(cur)
    used=set(); vels=[]
    for x,y in cur:
        best=None; bd=999
        for j,(px,py) in enumerate(prev):
            if j in used: continue
            d=(x-px)**2+(y-py)**2
            if d<bd: bd=d; best=j
        if best is not None and bd<500:
            used.add(best); px,py=prev[best]
            # positions advanced roughly six game frames per bullet-phase step
            vels.append(((x-px)/6.0,(y-py)/6.0))
        else:
            vels.append((0.0,0.0))
    return vels

def dodge_once(env,obs,prev=None,verbose=False):
    st=obs['state']
    sx=float(st.get('soul_x') or 320); sy=float(st.get('soul_y') or 320)
    cur=parse_bullets(st)
    if not cur:
        obs,*_=step(env,{})
        return obs,cur,{}
    vels=estimate_velocities(cur,prev or [])
    dirs=[(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
    # loose box bounds; avoid hugging edges, but don't make center-seeking override danger
    xmin,xmax,ymin,ymax=235,405,245,395
    best=None
    for dx,dy in dirs:
        mag=math.hypot(dx,dy) or 1
        # battle soul roughly 2.2 px/frame; inputs held four frames in a six-frame quantum
        nx=sx+(dx/mag)*2.2*4
        ny=sy+(dy/mag)*2.2*4
        if nx<xmin+6 or nx>xmax-6 or ny<ymin+6 or ny>ymax-6:
            edgepen=80
        else: edgepen=0
        mind=999; threat=0
        for (bx,by),(vx,vy) in zip(cur,vels):
            # Predict through this step and a little beyond.
            px=bx+vx*9; py=by+vy*9
            d=math.hypot(nx-px,ny-py)
            mind=min(mind,d)
            threat+=max(0,28-d)*2
            # also penalize current close bullets strongly
            cd=math.hypot(nx-bx,ny-by)
            threat+=max(0,18-cd)*4
        score=mind*3-threat-edgepen-abs(nx-320)*0.03
        if best is None or score>best[0]: best=(score,dx,dy,mind)
    _,dx,dy,mind=best
    keys={}
    if dx>0: keys['right']=True
    elif dx<0: keys['left']=True
    if dy>0: keys['down']=True
    elif dy<0: keys['up']=True
    if verbose: print('dodge soul',sx,sy,'move',dx,dy,'mind',mind,'nblt',len(cur))
    obs,*_=step(env,keys,4 if keys else 1)
    return obs,cur,keys

def in_main_menu(st):
    sx=st.get('soul_x'); sy=st.get('soul_y')
    return sx is not None and sy is not None and sx>=0 and sy>=420

def in_bullet_box(st):
    sx=st.get('soul_x'); sy=st.get('soul_y')
    return sx is not None and sy is not None and 180<=sx<=450 and 220<=sy<=430 and not in_main_menu(st)

def resolve_battle(env,obs,prefer_flee=True,max_turns=8,verbose=True):
    """Resolve a normal random encounter using only live menu state.
    Pacifist bias: flee early; if flight keeps failing, use a kind ACT and spare.
    """
    turns=0; acts_done=0; prevbul=[]; lastphase=''
    for i in range(260):
        st=obs['state']
        if not st.get('in_battle'):
            return obs,True,turns
        hp=st.get('hp'); sx=st.get('soul_x'); sy=st.get('soul_y')
        bl=parse_bullets(st)
        if verbose: print('battle',i,'turn',turns,'hp',hp,'soul',sx,sy,'blt',len(bl),'menu',in_main_menu(st))
        if bl or in_bullet_box(st):
            obs,prevbul,_=dodge_once(env,obs,prevbul)
            lastphase='bullets'
            continue
        if in_main_menu(st):
            turns+=1
            # Flee on the first two opportunities. If still stuck, be kind and spare.
            if prefer_flee and turns<=2:
                obs,ok,how=choose_spare(env,obs)
                if verbose: print(' mercy action',ok,how)
            else:
                prefs=['Compliment','Console','Terrorize','Talk','Check']
                obs,picked=select_act(env,obs,prefs)
                if verbose: print(' act picked',picked)
                if picked: acts_done+=1
                else: obs,ok,how=choose_spare(env,obs)
            lastphase='menu'
            continue
        # If a submenu is open unexpectedly, z is usually confirm; x backs out.
        if sx is not None and sy is not None and 0<sy<400 and not bl:
            head=str(st.get('msg','')).split('|||')[0]
            if any(w in head for w in ['Spare','Flee','Check','Compliment','Console','Terrorize','Talk']):
                obs,*_=step(env,{'x':True},2)
                continue
        # Dialogue/attack transition: wait, then z occasionally to advance text.
        if i%3==2:
            obs,*_=tap(env,'z',2)
        else:
            obs,*_=step(env,{})
        lastphase='transition'
    return obs,False,turns

def nav_with_battles(env, tx, ty, max_moves=80, hold=8, verbose=True):
    """Closed-loop walk toward a coordinate, resolving random battles when they interrupt."""
    from stepper import step
    obs=None
    for i in range(max_moves):
        if obs is None:
            st=env.ipc.read_state() or {}
        else: st=obs['state']
        x,y=st.get('px'),st.get('py')
        if verbose: print('navb',i,(x,y),'target',(tx,ty),'battle',st.get('in_battle'),'dlg',st.get('dialogue'))
        if st.get('in_battle'):
            obs,ok,turns=resolve_battle(env,obs or env._obs(st),verbose=verbose)
            if not ok: return obs,st,False,'battle-unresolved'
            continue
        if st.get('dialogue'):
            return obs,st,False,'dialogue'
        if x is None or y is None: return obs,st,False,'no-pos'
        if abs(x-tx)<=3 and abs(y-ty)<=3: return obs,st,True,'arrived'
        keys={}
        if x<tx-2: keys['right']=True
        elif x>tx+2: keys['left']=True
        if y<ty-2: keys['down']=True
        elif y>ty+2: keys['up']=True
        obs,*_=step(env,keys,hold)
    return obs,st,False,'max-moves'
