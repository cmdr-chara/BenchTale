import sys,math,json,time,os
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,print_state,clean_msg,log
import battlectl

# Toriel's box in battle logical coordinates (640x480). Staying off the bottom
# matters, but fire also spawns at the top, so the controller favors the middle.
XMIN,XMAX,YMIN,YMAX=235,405,205,390
MOVE=15.0
DTNOM=7.0

def parse(st):
    bl=st.get('blt')
    if not isinstance(bl,list): return []
    out=[]
    for x,y in bl:
        # Ignore far-offscreen entries; keep a small entering margin.
        if 215<=float(x)<=425 and 185<=float(y)<=400:
            out.append((float(x),float(y)))
    return out

class Tracker:
    def __init__(self):
        self.tracks=[]; self.nextid=0
    def update(self,dets,dt):
        # Greedy global nearest-neighbor matching against constant-velocity predictions.
        pairs=[]
        for ti,t in enumerate(self.tracks):
            px=t['x']+t['vx']*dt;py=t['y']+t['vy']*dt
            for di,(x,y) in enumerate(dets):
                d=math.hypot(x-px,y-py)
                pairs.append((d,ti,di))
        pairs.sort()
        usedt=set();usedd=set();assign={}
        for d,ti,di in pairs:
            if d>42: continue
            if ti in usedt or di in usedd: continue
            usedt.add(ti);usedd.add(di);assign[ti]=di
        new=[]
        for ti,t in enumerate(self.tracks):
            if ti in assign:
                x,y=dets[assign[ti]]
                ivx=(x-t['x'])/max(1.0,dt);ivy=(y-t['y'])/max(1.0,dt)
                # smooth velocities: fireballs curve, so exact finite differences are noisy
                a=0.55
                t['vx']=a*ivx+(1-a)*t.get('vx',0.0);t['vy']=a*ivy+(1-a)*t.get('vy',0.0)
                t['x']=x;t['y']=y;t['miss']=0;t['age']+=1
                new.append(t)
            else:
                t['miss']+=1
                if t['miss']<=1:new.append(t)
        for di,(x,y) in enumerate(dets):
            if di not in usedd:
                new.append({'id':self.nextid,'x':x,'y':y,'vx':0.0,'vy':0.0,'miss':0,'age':0})
                self.nextid+=1
        self.tracks=new
        return [t for t in self.tracks if t['miss']==0]

def choose_dodge(st,tracks):
    sx=float(st.get('soul_x') or 320);sy=float(st.get('soul_y') or 295)
    best=None
    for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
        mag=math.hypot(dx,dy) or 1
        ux,uy=dx/mag,dy/mag
        rx=sx+ux*MOVE;ry=sy+uy*MOVE
        nx=min(XMAX-8,max(XMIN+8,rx));ny=min(YMAX-8,max(YMIN+8,ry))
        wallpen=55*(abs(nx-rx)+abs(ny-ry))/MOVE
        risk=wallpen;mind=999.0
        for t in tracks:
            bx,by,vx,vy=t['x'],t['y'],t['vx'],t['vy']
            # Current + short forecast. Close-range current danger dominates;
            # forecast avoids stepping into curved streams.
            for h,w in ((0,4.0),(5,3.0),(11,2.0),(18,1.15),(26,0.55)):
                px=bx+vx*h;py=by+vy*h
                d=math.hypot(nx-px,ny-py)
                if h==0:mind=min(mind,d)
                if d<38:risk+=(38-d)*w
                if d<20:risk+=145*w
        # soft positional prior: center lane, slightly above vertical middle.
        if ny>332:risk+=(ny-332)*3.6
        if ny<226:risk+=(226-ny)*2.4
        risk+=abs(nx-320)*0.025+abs(ny-294)*0.08
        # small no-move penalty prevents jitter but is deliberately tiny
        if dx==0 and dy==0:risk+=0.3
        score=-risk+min(mind,48)*0.22
        if best is None or score>best[0]:best=(score,dx,dy,nx,ny,mind,risk)
    return best

def first_item_id(st):
    try:return int(str(st.get('items_csv','')).split(',')[0])
    except:return 0

def use_first_item(env,obs):
    obs,ok=battlectl.open_main(env,obs,2)
    head=str(obs['state'].get('msg','')).split('|||')[0]
    print('item open',ok,repr(head[:90]),flush=True)
    if ok and ('MnstrCndy' in head or 'Pie' in head):
        obs,*_=tap(env,'z',3)
        return obs,True
    return obs,False

def main():
    env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=False)
    tracker=Tracker();spares=0;items_used=0;lasthp=obs['state'].get('hp');lastframe=None
    fout=open('runs/devin_swe1/toriel3_bullets.jsonl','w')
    t0=time.time()
    for i in range(1800):
        st=obs['state']
        if not st.get('in_battle'):
            print('BATTLE_END iter',i,'spares',spares,'hp',st.get('hp'),'plot',st.get('plot'),'room',st.get('room_name'),flush=True)
            break
        hp=st.get('hp');sx=st.get('soul_x');sy=st.get('soul_y');cur=parse(st);frame=st.get('frame')
        if hp!=lasthp:
            print('HPCHANGE',lasthp,'->',hp,'iter',i,'frame',frame,'soul',sx,sy,'blt',len(cur),flush=True)
            lasthp=hp
        if cur:
            fout.write(json.dumps({'frame':frame,'soul':[sx,sy],'hp':hp,'blt':cur})+'\n');fout.flush()
        if i%40==0:
            print('iter',i,'hp',hp,'soul',sx,sy,'blt',len(cur),'spares',spares,'itemid',first_item_id(st),'fps',round(i/max(1,time.time()-t0),1),repr(clean_msg(st.get('msg',''))[:45]),flush=True)
        if battlectl.in_main_menu(st) and hp is not None and hp<=8 and first_item_id(st):
            obs,ok=use_first_item(env,obs)
            if ok:
                items_used+=1;print('ITEM_USED',items_used,'idwas',first_item_id(st),'at hp',hp,flush=True)
            continue
        # Bullet phase. Also treat an in-box soul with no bullets as bullet phase setup.
        inbox=sx is not None and sy is not None and 220<=sx<=425 and 190<=sy<=400 and not battlectl.in_main_menu(st)
        if cur or inbox:
            dt=max(3,min(14,(frame or 0)-(lastframe or (frame or 0)-7)))
            tracks=tracker.update(cur,dt) if cur else []
            if cur:
                score,dx,dy,nx,ny,mind,risk=choose_dodge(st,tracks)
                keys={}
                if dx>0:keys['right']=True
                elif dx<0:keys['left']=True
                if dy>0:keys['down']=True
                elif dy<0:keys['up']=True
                if i%10==0:print('dodge',sx,sy,'dir',dx,dy,'target',round(nx,1),round(ny,1),'mind',round(mind,1),'risk',round(risk,1),'n',len(cur),flush=True)
                obs,*_=step(env,keys,4 if keys else 1)
            else:
                obs,*_=step(env,{},1)
            lastframe=frame
            continue
        tracker=Tracker();lastframe=None
        if battlectl.in_main_menu(st):
            obs,ok=battlectl.open_main(env,obs,3)
            head=str(obs['state'].get('msg','')).split('|||')[0]
            if ok and 'Spare' in head:
                obs,*_=tap(env,'z',3)
                spares+=1
                print('SPARE_TRIED',spares,'hp',hp,'iter',i,'frame',frame,flush=True)
            else:
                print('mercy open fail',ok,repr(head[:80]),flush=True)
                obs,*_=step(env,{})
            continue
        # Negative/offscreen soul means battle text is up. z advances completed typewriter lines.
        if sx is not None and sx<0:
            obs,*_=tap(env,'z',2)
        else:
            obs,*_=step(env,{},1)
    else:
        print('LOOP_EXHAUSTED',flush=True)
    fout.close()
    print_state(obs['state'])

if __name__=='__main__':main()
