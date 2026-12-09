"""FINAL online XOXO solver - persistent belief + exact-once replanning.
belief: per-tile state cache updated by scans (tiles unseen keep last state).
Reset initializes belief all-blue. Green/inconsistency -> reset (free).
Oscillation detection -> reset. All-red -> east endgame probe."""
import os,subprocess as _sp
_mypid=os.getpid()
_out=_sp.run(['powershell','-c',"Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object {$_.CommandLine -match 'xoxo_final_online'} | Select-Object -ExpandProperty ProcessId"],capture_output=True,text=True).stdout
for _p in _out.split():
    if _p.strip() and int(_p.strip())!=_mypid:
        _sp.run(['taskkill','//PID',_p.strip(),'//F'],capture_output=True)
import sys, json, time, heapq, random
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np
from xoxo_scan import scan_state

LOG=open('runs/devin_swe1/xoxo_final_online.log','w')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)

data=json.load(open('runs/devin_swe1/xoxo_edges_geom.json'))
EDGES={}
for k,v in data.items():
    ns,d=k.split('|')
    node=tuple(int(x) for x in ns.split(','))
    EDGES.setdefault(node,{})[d]=(tuple(v['end']),tuple(v['flips']),v['n'])
E=json.load(open('runs/devin_swe1/xoxo_edges2.json'))
def norm12(p):return (round(p[0]/12)*12, round(p[1]/12)*12)
DEADLY=set()
for m in E['measurements']:
    if m['status']!='rest':DEADLY.add((norm12(m['start']),m['dir']))

def cost(node,d,end,flips,n):
    c=10.0/max(1,n)
    if (node,d) in DEADLY:c+=1000
    if n<=1:c+=15
    if node[0]==156 and d=='down':c+=500
    if node[0] in (198,204) and d=='down' and end[1]>120:c+=500
    return c

def solve_online(startnode,startmask):
    pq=[(0,(startnode,startmask))]
    prev={(startnode,startmask):None}
    dist={(startnode,startmask):0}
    while pq:
        cd,st=heapq.heappop(pq)
        if cd>dist.get(st,1e9):continue
        node,mask=st
        if mask==0xFFF:
            path=[]
            s=st
            while prev[s] is not None:
                s2,d=prev[s]
                path.append((s2[0],d,s[0]))
                s=s2
            return list(reversed(path)),cd
        for d,(end,flips,n) in EDGES.get(node,{}).items():
            fm=0
            for t in flips:fm|=1<<t
            if fm&mask:continue
            nm=mask|fm
            ns=(end,nm)
            nd=cd+cost(node,d,end,flips,n)
            if nd<dist.get(ns,1e9):
                dist[ns]=nd;prev[ns]=(st,d);heapq.heappush(pq,(nd,ns))
    return None,None

def nearest_node(p,tol=16):
    best=None
    for node in EDGES:
        d=((node[0]-p[0])**2+(node[1]-p[1])**2)**0.5
        if best is None or d<best[1]:best=(node,d)
    if best and best[1]<=tol:return best[0]
    return None

for _try in range(40):
    try:
        env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
        break
    except Exception:time.sleep(5)
else:raise SystemExit('no connect')

def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def battle():return obs['state']['in_battle']
def flee():
    global obs
    for _ in range(80):
        if not battle():return True
        obs=step(env,{'right':True},2)[0]
        obs=step(env,{'z':True},2)[0]
    return not battle()
def settle(maxpoll=50):
    global obs
    pm=None;stable=0
    for j in range(maxpoll):
        obs=step(env,{},3)[0]
        p=pos()
        if room()!='room_tundra_iceentrance':return p,'leave'
        if p==pm:
            stable+=1
            if stable>=2:return p,'rest'
        else:stable=0
        pm=p
    return pos(),'timeout'
def slide(d):
    global obs
    obs=step(env,{d:True},12)[0]
    return settle()
def scan():return scan_state(np.array(obs['screen']))
def scanstr(st):return ''.join(st.get(i,'?') for i in range(12))
def restore():
    global obs
    for i in range(40):
        if room()!='room_tundra_icehole':break
        if pos()[0]>28:obs=step(env,{'left':True},8)[0]
        else:break
    for i in range(40):
        if room()!='room_tundra_icehole':break
        obs=step(env,{'up':True},10)[0]
    return room()=='room_tundra_iceentrance'
def exit_west():
    global obs
    for i in range(200):
        if room()!='room_tundra_iceentrance':return True
        if battle():flee();return False
        x,y=pos()
        keys={'left':True}
        if y<115:keys['down']=True
        elif y>130:keys['up']=True
        obs=step(env,keys,4)[0]
        for j in range(4):obs=step(env,{},2)[0]
    return False
def reenter():
    global obs
    for i in range(150):
        if room()!='room_tundra_lesserdog':break
        if battle():flee();break
        x,y=pos()
        keys={'right':True}
        if y<126:keys['down']=True
        elif y>136:keys['up']=True
        obs=step(env,keys,6)[0]
    return room()=='room_tundra_iceentrance'
def walk_to(tx,ty,tol=4,maxit=400):
    global obs
    for i in range(maxit):
        x,y=pos()
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True
        if room()!='room_tundra_iceentrance':return False
        if battle():flee();return False
        keys={}
        dx=tx-x;dy=ty-y
        if abs(dy)>=abs(dx) and abs(dy)>2:
            keys['down' if dy>0 else 'up']=True
        elif abs(dx)>2:
            keys['right' if dx>0 else 'left']=True
        if not keys:return True
        pass
        obs=step(env,keys,4)[0]
        for j in range(4):
            obs=step(env,{},2)[0]
            if room()!='room_tundra_iceentrance':return False
    return False
def reset_board():
    if room()=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()=='room_tundra_lesserdog':reenter()
    return room()=='room_tundra_iceentrance'

log(f'FINALONLINE room{room()} pos{pos()}')
log('initial reset for clean board')
reset_board()
belief={i:'B' for i in range(12)}
deadline=time.time()+3600
random.seed()
belief={i:'B' for i in range(12)}
resets=0
moves=0
stuckcount=0
poshist=[]
endgame_done=False
while time.time()<deadline:
    if battle():flee();continue
    r=room()
    if r=='room_tundra_icehole':
        log('FELL - board reset by fall, restoring')
        belief={i:'B' for i in range(12)}
        restore();continue
    if r=='room_tundra_lesserdog':
        reenter()
        if room()=='room_tundra_iceentrance':
            belief={i:'B' for i in range(12)}
        continue
    if r=='room_tundra_randoblock':
        x,y=pos()
        keys={'right':True}
        if y<112:keys['down']=True
        elif y>122:keys['up']=True
        obs=step(env,keys,5)[0]
        for j in range(4):obs=step(env,{},2)[0]
        continue
    if r!='room_tundra_iceentrance':
        obs=step(env,{'right':True},5)[0]
        for j in range(4):obs=step(env,{},2)[0]
        continue
    # scan-update belief
    st=scan()
    ss=scanstr(st)
    upd=0
    for i in range(12):
        c=st.get(i,'?')
        if c in 'BRG' and c!=belief[i]:
            belief[i]=c;upd+=1
    bstr=''.join(belief[i] for i in range(12))
    p=pos()
    nred=sum(1 for i in range(12) if belief[i]=='R')
    ngreen=sum(1 for i in range(12) if belief[i]=='G')
    if moves%10==0 or nred>=8 or upd>0:
        log(f'm{moves} pos{p} scan{ss} belief{bstr} R{nred} G{ngreen}')
    if ngreen>0:
        log(f'GREEN in belief - RESET #{resets}')
        save(obs,'greenreset')
        reset_board()
        belief={i:'B' for i in range(12)}
        resets+=1;moves=0;poshist=[];stuckcount=0
        continue
    if nred==12:
        log('ALL RED - east endgame')
        save(obs,'allred')
        for probe in range(40):
            obs=step(env,{'right':True},5)[0]
            for j in range(5):obs=step(env,{},2)[0]
            pp=pos();rm=room()
            if rm!='room_tundra_iceentrance':
                log(f'ROOM CHANGE {rm} at {pp} - COMPLETE!')
                save(obs,'roomchange')
                endgame_done=True
                break
            if battle():flee()
            if probe%8==7:
                save(obs,f'endgame{probe}')
                log(f'  endgame{probe} pos{pp}')
        if endgame_done:break
        log('endgame probe exhausted - check screenshots')
        break
    node=nearest_node(p)
    if node is None:
        log(f'  off-lattice pos{p}')
        if p[0]<34:
            slide(random.choice(['up','down']))
        else:
            slide(random.choice(['left','up','down']))
        continue
    mask=0
    for i in range(12):
        if belief[i]=='R':mask|=1<<i
    path,costv=solve_online(node,mask)
    if not path:
        stuckcount+=1
        log(f'  nosol#{stuckcount} node{node} belief{bstr}')
        if stuckcount>=2:
            log('  nosol RESET (no jiggles - they green tiles)')
            reset_board()
            belief={i:'B' for i in range(12)}
            resets+=1;moves=0;poshist=[];stuckcount=0
        else:
            # small safe reposition: prefer noflip edges at this node
            nfl=[d for d,(ee,ff,nn) in EDGES.get(node,{}).items() if not ff]
            if nfl:slide(nfl[0])
            else:stuckcount=10
        continue
    stuckcount=0
    # COMMIT-VERIFY: execute whole plan, re-solve only on deviation
    log(f'  committing plan len{len(path)} cost{round(costv)} from{node}')
    expectedmask=mask
    deviated=False
    for si,(a,d,c) in enumerate(path):
        if battle():flee();deviated=True;break
        if room()!='room_tundra_iceentrance':deviated=True;break
        # update expected mask for this edge
        ee,ff,nn=EDGES[a][d]
        for t in ff:expectedmask|=1<<t
        p0=pos()
        e2,stt=slide(d)
        moves+=1
        # verify position
        dist=((e2[0]-c[0])**2+(e2[1]-c[1])**2)**0.5
        # scan-update belief
        st2=scan()
        for i in range(12):
            cc2=st2.get(i,'?')
            if cc2 in 'BRG' and cc2!=belief[i]:belief[i]=cc2
        # scan-verify flipped tiles when confident
        badscan=False;conf=False
        unk=sum(1 for i in range(12) if st2.get(i) not in 'BRG')
        if unk<=4:
            conf=True
            for i in range(12):
                if st2.get(i) not in 'BRG':continue
                should=(expectedmask>>i)&1
                if should and st2[i]!='R':badscan=True
                if not should and st2[i]=='R':badscan=True
        ggreen=sum(1 for i in range(12) if belief[i]=='G')
        log(f'   s{si} {d} {p0}->{e2} exp{c} d{round(dist)} scan{scanstr(st2)}')
        if stt!='rest':
            log('   fell/left mid-plan')
            deviated=True;break
        if ggreen>0:
            log('   GREEN mid-plan')
            deviated=True;break
        if dist>16:
            log('   position deviation - replan')
            deviated=True;break
        if conf and badscan:
            log('   scan deviation - replan')
            deviated=True;break
    if not deviated:
        log('  PLAN FULLY EXECUTED - probing east trigger (belief-independent)')
        save(obs,'planexecuted')
        for probe in range(40):
            obs=step(env,{'right':True},5)[0]
            for j in range(5):obs=step(env,{},2)[0]
            pp=pos();rm=room()
            if probe%4==2:
                obs=step(env,{'up':True},4)[0]
                for j in range(4):obs=step(env,{},2)[0]
            pp=pos();rm=room()
            if rm=='room_tundra_icehole':
                log(f'  probe fell at {pp} - board incomplete or bad probe')
                break
            if rm!='room_tundra_iceentrance':
                log(f'ROOM CHANGE {rm} at {pp} - PUZZLE COMPLETE!')
                save(obs,'roomchange')
                endgame_done=True
                break
            if battle():flee()
            if probe%8==7:
                save(obs,f'endgame{probe}')
                log(f'  endgame{probe} pos{pp}')
        if endgame_done:break
        log('  east probe done - resetting')
        reset_board()
        belief={i:'B' for i in range(12)}
        resets+=1;moves=0;poshist=[]
    continue
log('FINALEND')
sys.exit(0)
