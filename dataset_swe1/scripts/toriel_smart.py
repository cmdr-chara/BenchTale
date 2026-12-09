import sys,math,json,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,save,print_state,clean_msg,log,note
import battlectl

XMIN,XMAX,YMIN,YMAX=235,405,205,390
MOVE=10.0  # approximate soul displacement for a 4-frame hold in one 6-frame quantum

def parse(st):
    bl=st.get('blt')
    return [(float(x),float(y)) for x,y in bl] if isinstance(bl,list) else []

def velocities(cur,prev,dt=6.0):
    # The bridge's bullet ordering appears creation-stable; use indices when possible.
    if prev and len(cur)==len(prev):
        return [((x-px)/dt,(y-py)/dt) for (x,y),(px,py) in zip(cur,prev)]
    out=[]; used=set()
    for x,y in cur:
        best=None; bd=10**9
        for j,(px,py) in enumerate(prev or []):
            if j in used: continue
            d=(x-px)*(x-px)+(y-py)*(y-py)
            if d<bd: bd=d;best=j
        if best is not None and bd<42*42:
            used.add(best);px,py=prev[best];out.append(((x-px)/dt,(y-py)/dt))
        else: out.append((0.0,0.0))
    return out

def choose_dodge(st,cur,vels):
    sx=float(st.get('soul_x') or 320);sy=float(st.get('soul_y') or 295)
    best=None
    for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
        mag=math.hypot(dx,dy) or 1
        ux,uy=dx/mag,dy/mag
        nx=sx+ux*MOVE;ny=sy+uy*MOVE
        # clamping costs wall-hugging rather than pretending we can leave the box
        cx=min(XMAX-8,max(XMIN+8,nx));cy=min(YMAX-8,max(YMIN+8,ny))
        wallpen=45*(abs(cx-nx)+abs(cy-ny))/MOVE
        nx,ny=cx,cy
        risk=0.0;mind=999.0
        for (bx,by),(vx,vy) in zip(cur,vels):
            # curved fireball streams are dangerous mainly for the next third-second.
            for h,w in ((0,3.0),(5,2.5),(10,1.8),(16,1.1),(24,0.55)):
                px=bx+vx*h;py=by+vy*h
                d=math.hypot(nx-px,ny-py)
                mind=min(mind,d)
                if d<34: risk+=(34-d)*w
                if d<17: risk+=170*w
        # prefer upper-middle lanes: the bottom third was consistently lethal in attempt 1
        if ny>315: risk+=(ny-315)*3.2
        if ny<218: risk+=(218-ny)*1.8
        # weak centering keeps options open, but does not override danger
        risk+=abs(nx-320)*0.035+max(0,ny-285)*0.15
        score=-risk+min(mind,45)*0.18
        if best is None or score>best[0]:best=(score,dx,dy,nx,ny,mind,risk)
    return best

def use_first_item(env,obs):
    obs,ok=battlectl.open_main(env,obs,2)
    head=str(obs['state'].get('msg','')).split('|||')[0]
    print('item open',ok,repr(head[:100]),flush=True)
    if ok and ('MnstrCndy' in head or 'Pie' in head):
        obs,*_=tap(env,'z',3)
        return obs,True
    return obs,False

def main():
    env,obs=connect(step_frames=30,battle_step_frames=2)
    prev=[];prevframe=None;spares=1;items_used=0;lasthp=obs['state'].get('hp')
    fout=open('runs/devin_swe1/toriel_bullets.jsonl','a')
    for i in range(650):
        st=obs['state']
        if not st.get('in_battle'):
            print('BATTLE_END iter',i,'spares',spares,'hp',st.get('hp'),'plot',st.get('plot'),'room',st.get('room_name'),flush=True)
            break
        hp=st.get('hp');sx=st.get('soul_x');sy=st.get('soul_y');cur=parse(st)
        if hp!=lasthp:
            print('HPCHANGE',lasthp,'->',hp,'iter',i,'frame',st.get('frame'),'soul',sx,sy,'blt',len(cur),flush=True)
            log(f"- Toriel's fire catches me at {hp} HP. I hate how much it hurts, but every scorch is one more proof I can still refuse her terms: no violence, just endurance.")
            lasthp=hp
        if cur:
            rec={'frame':st.get('frame'),'soul':[sx,sy],'hp':hp,'blt':cur}
            fout.write(json.dumps(rec)+'\n');fout.flush()
        if i%30==0:
            print('iter',i,'hp',hp,'soul',sx,sy,'blt',len(cur),'spares',spares,'items',st.get('items_csv'),repr(clean_msg(st.get('msg',''))[:60]),flush=True)
        # Emergency food only from the main menu. First inventory slot is candy until candies run out, then pie shifts down.
        if battlectl.in_main_menu(st) and hp is not None and hp<=8 and any(x not in (0,'0') for x in str(st.get('items_csv','')).split(',')[:3]):
            obs,ok=use_first_item(env,obs)
            if ok:
                items_used+=1;print('ITEM_USED',items_used,'at hp',hp,flush=True)
            continue
        if cur:
            dt=max(1,(st.get('frame') or 0)-(prevframe or (st.get('frame') or 0)-6))
            vels=velocities(cur,prev,dt)
            score,dx,dy,nx,ny,mind,risk=choose_dodge(st,cur,vels)
            keys={}
            if dx>0:keys['right']=True
            elif dx<0:keys['left']=True
            if dy>0:keys['down']=True
            elif dy<0:keys['up']=True
            if i%8==0: print('dodge',sx,sy,'->',round(nx,1),round(ny,1),'dir',dx,dy,'mind',round(mind,1),'risk',round(risk,1),'n',len(cur),flush=True)
            obs,*_=step(env,keys,4 if keys else 1)
            prev=cur;prevframe=st.get('frame')
            continue
        prev=[];prevframe=None
        if battlectl.in_main_menu(st):
            obs,ok=battlectl.open_main(env,obs,3)
            head=str(obs['state'].get('msg','')).split('|||')[0]
            if ok and 'Spare' in head:
                obs,*_=tap(env,'z',3)
                spares+=1
                print('SPARE_TRIED',spares,'hp',hp,'iter',i,'frame',st.get('frame'),flush=True)
            else:
                print('mercy open fail',ok,repr(head[:80]),flush=True)
                obs,*_=step(env,{})
            continue
        # attack-transition text: advance when soul hidden, otherwise wait.
        if sx is not None and sx<0:
            obs,*_=tap(env,'z',2)
        else:
            obs,*_=step(env,{},2)
    else:
        print('LOOP_EXHAUSTED',flush=True)
    fout.close()
    save(obs,'toriel_smart_end')
    print_state(obs['state'])

if __name__=='__main__': main()
