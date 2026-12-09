"""Full pipeline: spaghetti save -> switch -> descent -> Dogi fight with reactive-flip axe dodging."""
import sys,math,json,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,save,clean_msg,print_state
from redo import goto,advance_text,pos,checkbattle
from osmenu import os_tap,os_main_index
from fight_dogi import in_menu,in_box,raw_bullets,nav_grid,CHECK,PET,RESNIFF,ROLL
import toriel_smart2 as smart

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
LOG=open('runs/devin_swe1/fullrun.log','a')
def log(*a):
    m=' '.join(str(x) for x in a)
    print(m,flush=True);LOG.write(m+'\n');LOG.flush()

# ---------- phase 1: redo route ----------
log('=== PHASE 1 redo route, hp',obs['state'].get('hp'))
obs,r=advance_text(env,obs)
for p in [(250,140),(295,140)]:
    obs,ok,n=goto(env,obs,*p)
    log('goto',p,ok,pos(obs))
obs,*_=step(env,{'right':True},35)
log('room',obs['state']['room_name'],pos(obs))
# switch
obs,ok,n=goto(env,obs,398,144)
log('goto switch',ok,pos(obs))
obs,*_=step(env,{'up':True},1)
obs,*_=tap(env,'z',2)
obs,*_=step(env,{},20)
log('plot after switch z',obs['state']['plot'])
obs,r=advance_text(env,obs)
log('advance',r,'plot',obs['state']['plot'])
# descent
route=[(180,150),(160,186),(100,186),(100,250),(152,340),(130,360),(130,460),(144,468),(180,450),(220,430),(260,420),(282,399),(303,378),(300,405),(340,405),(447,402)]
for p in route:
    obs,ok,n=goto(env,obs,*p)
    log('goto',p,ok,pos(obs),'hp',obs['state'].get('hp'))
    if not ok:
        log('STUCK ABORT',pos(obs));save(obs,'fullrun_stuck');sys.exit(1)
    if obs['state'].get('interact')==1:
        log('TRIGGER');break
save(obs,'fullrun_trigger')

# ---------- phase 2: cutscene ----------
log('=== PHASE 2 cutscene')
for i in range(60):
    st=obs['state']
    if st.get('in_battle'):break
    if i%3==0:obs,*_=tap(env,'z',2)
    else:obs,*_=step(env,{},20)
log('inbattle',obs['state'].get('in_battle'),'hp',obs['state'].get('hp'))

# ---------- phase 3: fight ----------
def wait_menu(obs):
    for i in range(150):
        st=obs['state']
        if in_menu(st):return obs,True
        if not st.get('in_battle'):return obs,False
        sx=st.get('soul_x')
        if sx is not None and sx<0:
            if i%3==0:obs,*_=tap(env,'z',2)
            else:obs,*_=step(env,{},2)
        else:
            obs,*_=step(env,{},2)
    return obs,False

def reactive_turn(obs,label):
    """Survive enemy turn: axes -> reactive vertical flip; many bullets -> stand still unless hurt."""
    fout=open(f'runs/devin_swe1/{label}.jsonl','w')
    hp0=obs['state'].get('hp');mode='unknown'
    ytop,ybot=215,380
    home=ybot;target=ybot
    tracker=smart.Tracker();lastframe=None
    shotdone=False
    for i in range(500):
        st=obs['state']
        if not st.get('in_battle'):
            fout.close();return obs,'ended'
        if in_menu(st):
            log(label,'menu i',i,'hp',st.get('hp'))
            fout.close();return obs,'menu'
        sx,sy=st.get('soul_x'),st.get('soul_y');bl=raw_bullets(st);frame=st.get('frame')
        if in_box(st) or bl:
            if bl:
                fout.write(json.dumps({'i':i,'frame':frame,'soul':[sx,sy],'hp':st.get('hp'),'blt':bl,'mode':mode,'target':target})+'\n');fout.flush()
                if not shotdone:save(obs,label+'_shot');shotdone=True
                if mode=='unknown':
                    mode='axes' if len(bl)<=3 else 'many'
                    log(label,'classified',mode,'n',len(bl))
            if mode=='axes' and bl:
                # threat detection: any bullet within 30px of my row and within x-range of box
                threat=False
                for bx,by in bl:
                    if sy is not None and abs(by-sy)<30:threat=True
                if threat:
                    # flip away from current position
                    target=ytop if (sy or 300)>(ytop+ybot)/2 else ybot
                keys={}
                if sy is not None:
                    if sy<target-6:keys['down']=True
                    elif sy>target+6:keys['up']=True
                # slight horizontal centering to dodge edge cases
                if sx is not None:
                    if sx<300:keys['right']=True
                    elif sx>340:keys['left']=True
                # avoid running horizontally into bullets: cancel horizontal if bullet near that side
                obs,*_=step(env,keys,4 if keys else 1)
            elif mode=='many':
                hp=st.get('hp')
                if hp is not None and hp0 is not None and hp<hp0:
                    # falling back: gentle dodge using repulsion
                    rx=ry=0.0
                    for bx,by in bl:
                        dx,dy=(sx or 320)-bx,(sy or 300)-by
                        d2=dx*dx+dy*dy+1.0
                        rx+=dx/d2;ry+=dy/d2
                    keys={}
                    if rx>0.0002 and (sx or 0)<380:keys['right']=True
                    elif rx<-0.0002 and (sx or 999)>250:keys['left']=True
                    if ry>0.0002 and (sy or 0)<385:keys['down']=True
                    elif ry<-0.0002 and (sy or 999)>215:keys['up']=True
                    obs,*_=step(env,keys,3)
                else:
                    obs,*_=step(env,{},2)
            else:
                obs,*_=step(env,{},2)
            if i%60==0:log(label,'i',i,'mode',mode,'hp',st.get('hp'),'soul',sx,sy,'blt',len(bl),'target',target)
            continue
        if sx is not None and sx<0:
            if i%3==0:obs,*_=tap(env,'z',2)
            else:obs,*_=step(env,{},2)
        else:
            obs,*_=step(env,{},2)
    fout.close();return obs,'loop'

def do_act2(obs,dog,actxy,label):
    obs,ok=wait_menu(obs)
    if not ok:log(label,'no menu');return obs,False
    obs,ok=os_main_index(env,obs,1)
    obs,*_=tap(env,'z',2)
    obs,*_=step(env,{},8)
    if dog==1:
        os_tap(env,'down')
        st=env.ipc.wait_state();obs=env._obs(st)
    obs,*_=tap(env,'z',2)
    obs,*_=step(env,{},8)
    obs,ok2=nav_grid(env,obs,*actxy)
    log(label,'grid',ok2,'soul',obs['state'].get('soul_x'),obs['state'].get('soul_y'))
    obs,*_=tap(env,'z',2)
    obs,*_=step(env,{},10)
    log(label,'result',repr(clean_msg(obs['state'].get('msg','')).split('|||')[0][:130]))
    return obs,True

log('=== PHASE 3 fight')
rounds=[('roll',0,ROLL),('resniff',0,RESNIFF),('pet1',0,PET),('pet2',1,PET)]
for name,dog,actpos in rounds:
    if not obs['state'].get('in_battle'):log('battle over before',name);break
    obs,ok=do_act2(obs,dog,actpos,name)
    if not ok:break
    hpb=obs['state'].get('hp')
    obs,res=reactive_turn(obs,name+'_turn')
    log(name,'turn end',res,'hp',hpb,'->',obs['state'].get('hp'))
    save(obs,'fullrun_after_'+name)
    if (obs['state'].get('hp') or 0)<=0:log('DIED at',name);break

# spare loop
if obs['state'].get('in_battle') and (obs['state'].get('hp') or 0)>0:
    for attempt in range(6):
        obs,ok=wait_menu(obs)
        if not ok:break
        log('spare attempt',attempt,'hp',obs['state'].get('hp'),repr(clean_msg(obs['state'].get('msg','')).split('|||')[0][:120]))
        obs,ok=os_main_index(env,obs,3)
        obs,*_=tap(env,'z',2)
        obs,*_=step(env,{},8)
        obs,*_=tap(env,'z',2)  # Spare top entry
        for i in range(80):
            obs,*_=step(env,{},6)
            st=obs['state']
            if not st.get('in_battle'):log('SPARED!');break
            if in_menu(st):break
            sx=st.get('soul_x')
            if sx is not None and sx<0 and i%3==0:obs,*_=tap(env,'z',2)
        if not obs['state'].get('in_battle'):break
        obs,res=reactive_turn(obs,'spareextra'+str(attempt))
        log('spare extra turn',res,'hp',obs['state'].get('hp'))
        if (obs['state'].get('hp') or 0)<=0:break

st=obs['state']
log('FINAL inbattle',st.get('in_battle'),'hp',st.get('hp'),'plot',st.get('plot'),'kills',st.get('kills'),'gold',st.get('gold'))
save(obs,'fullrun_final')
print_state(st)
