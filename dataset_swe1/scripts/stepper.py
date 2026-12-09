"""Personal harness helpers for this run (no game data involved)."""
import sys, os, json, re, time
sys.path.insert(0, os.path.abspath('env'))
os.environ.setdefault('UBENCH_GAME_SPEED','90')
from undertale_bench import UndertaleEnv
from PIL import Image

RUN='runs/devin_swe1'

def clean_msg(msg):
    if not msg: return ''
    # Strip common GameMaker typewriter control codes enough for human reading.
    s=str(msg)
    s=re.sub(r'\\E\d','',s)
    s=re.sub(r'\^\d+','',s)
    s=s.replace('&','\n').replace('%','|')
    s=re.sub(r'[| ]+$','',s)
    return s

def brief(st):
    keys=['frame','room','room_name','px','py','hp','maxhp','gold','plot','in_battle','dialogue','choicer','choice','battlegroup','myfight','interact','kills']
    d={k:st.get(k) for k in keys if k in st}
    if st.get('msg'): d['msg']=clean_msg(st.get('msg'))[-500:]
    if st.get('objs'): d['objs']=st.get('objs')
    if st.get('items_csv'): d['items']=st.get('items_csv')
    if st.get('blt') not in (None,[],''): d['blt']=st.get('blt')
    return d

def connect(step_frames=30,battle_step_frames=6,obs_screen=True):
    """Attach to the already-frozen game without adding another suspend count."""
    env=UndertaleEnv(mode='lite',obs_screen=obs_screen,step_frames=step_frames,battle_step_frames=battle_step_frames)
    env._attach()
    # A crashed/interrupted driver can leave the OS suspend count greater
    # than one. Fully drain it, then pause exactly once; otherwise step()
    # resumes only one count and waits forever for a still-frozen game.
    if env._pid:
        from undertale_bench import suspend as _susp
        for _ in range(8):
            try: _susp.resume(env._pid)
            except Exception: pass
        try:
            _susp.suspend(env._pid)
        except Exception: pass
    env._paused=True
    st=env.ipc.wait_state()
    return env,env._obs(st)

def save(obs,name):
    p=os.path.join(RUN,name+'.png')
    Image.fromarray(obs['screen']).save(p)
    return p

def log(line):
    with open(os.path.join(RUN,'playlog.md'),'a') as f: f.write(line.rstrip()+'\n')

def note(line):
    with open(os.path.join(RUN,'notes.md'),'a') as f: f.write(line.rstrip()+'\n')

def step(env,keys=None,hold=1):
    return env.step({'keys':keys or {},'hold_frames':hold})

def tap(env,key='z',hold=2):
    return step(env,{key:True},hold)

def move(env,*dirs,hold=10):
    return step(env,{d:True for d in dirs},hold)

def print_state(st):
    print(json.dumps(brief(st),ensure_ascii=False,indent=2))

def yellow_box(path):
    im=Image.open(path).convert('RGB')
    pts=[]
    for y in range(im.height):
        for x in range(im.width):
            r,g,b=im.getpixel((x,y))
            if r>220 and g>220 and b<100:
                pts.append((x,y))
    if not pts: return None
    return (min(x for x,y in pts),max(x for x,y in pts),min(y for x,y in pts),max(y for x,y in pts),len(pts))

def advance_overworld_dialogue(env, max_lines=12, verbose=True):
    """Advance normal overworld dialogue conservatively: wait for typewriter, then z."""
    obs=None; st={}
    for i in range(max_lines):
        for _ in range(2):
            obs,*_=step(env,{})
        obs,*_=tap(env,'z',2)
        st=obs['state']
        if verbose:
            print('adv',i,st.get('frame'),st.get('room_name'),st.get('dialogue'),repr(clean_msg(st.get('msg',''))[-80:]))
        if not st.get('dialogue'):
            break
    return obs,st

def nav(env, tx, ty, max_steps=30, hold=8, verbose=True, stop_events=True):
    """Naive closed-loop movement toward a coordinate using only live state."""
    obs=None; st=env.ipc.read_state() or {}
    for i in range(max_steps):
        st=obs['state'] if obs else (env.ipc.read_state() or {})
        x,y=st.get('px'),st.get('py')
        if x is None or y is None: return obs,st,False
        if abs(x-tx)<=3 and abs(y-ty)<=3: return obs,st,True
        keys={}
        if x<tx-2: keys['right']=True
        elif x>tx+2: keys['left']=True
        if y<ty-2: keys['down']=True
        elif y>ty+2: keys['up']=True
        obs,*_=step(env,keys,hold)
        st=obs['state']
        if verbose: print('nav',i,(x,y),'->',(st.get('px'),st.get('py')),'target',(tx,ty))
        if stop_events and (st.get('dialogue') or st.get('in_battle') or st.get('hp')!=st.get('maxhp')):
            return obs,st,False
    return obs,st,False

def nav_waypoints(env, pts, verbose=True):
    obs=None; st={}
    for p in pts:
        obs,st,ok=nav(env,*p,verbose=verbose)
        if not ok: return obs,st,False,p
    return obs,st,True,None
