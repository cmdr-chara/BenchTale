# expects env,obs,log in scope. Uses smart velocity-tracking screen dodger.
import sys,json
sys.path.insert(0,'runs/devin_swe1')
from dodgesmart import decide_smart,Tracker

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

def smart_turn(obs,label):
    fout=open(f'runs/devin_swe1/{label}.jsonl','w')
    hp0=obs['state'].get('hp')
    tracker=Tracker()
    shotdone=False
    for i in range(600):
        st=obs['state']
        if not st.get('in_battle'):
            fout.close();return obs,'ended'
        if in_menu(st):
            log(label,'menu i',i,'hp',st.get('hp'))
            fout.close();return obs,'menu'
        sx,sy=st.get('soul_x'),st.get('soul_y');bl=raw_bullets(st)
        if in_box(st) or bl:
            keys,why,a=decide_smart(obs['screen'],tracker)
            fout.write(json.dumps({'i':i,'soul':[sx,sy],'hp':st.get('hp'),'keys':list(keys),'why':why,'nblt':len(bl)})+'\n');fout.flush()
            if a is not None and not shotdone and bl:
                save(obs,label+'_shot');shotdone=True
            obs,*_=step(env,keys,3)
            if i%50==0:log(label,'i',i,'hp',st.get('hp'),'why',why,'keys',list(keys))
            continue
        if sx is not None and sx<0:
            if i%4==0:obs,*_=tap(env,'z',2)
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

def cancel_to_menu(obs):
    for _ in range(4):
        if in_menu(obs['state']):return obs
        obs,*_=tap(env,'x',2)
        obs,*_=step(env,{},8)
    return obs

log('=== smart fight phase')
rounds=[('roll',0,ROLL),('resniff',0,RESNIFF),('pet1',0,PET),('pet2',1,PET)]
for name,dog,actpos in rounds:
    if not obs['state'].get('in_battle'):log('battle over before',name);break
    obs=cancel_to_menu(obs)
    obs,ok=do_act2(obs,dog,actpos,name)
    if not ok:break
    hpb=obs['state'].get('hp')
    obs,res=smart_turn(obs,'smart_'+name)
    log(name,'turn end',res,'hp',hpb,'->',obs['state'].get('hp'))
    save(obs,'smart_after_'+name)
    if (obs['state'].get('hp') or 0)<=0:log('DIED at',name);break

if obs['state'].get('in_battle') and (obs['state'].get('hp') or 0)>0:
    for attempt in range(6):
        obs=cancel_to_menu(obs)
        obs,ok=wait_menu(obs)
        if not ok:break
        log('spare attempt',attempt,'hp',obs['state'].get('hp'),repr(clean_msg(obs['state'].get('msg','')).split('|||')[0][:120]))
        obs,ok=os_main_index(env,obs,3)
        obs,*_=tap(env,'z',2)
        obs,*_=step(env,{},8)
        obs,*_=tap(env,'z',2)
        for i in range(80):
            obs,*_=step(env,{},6)
            st=obs['state']
            if not st.get('in_battle'):log('SPARED!');break
            if in_menu(st):break
            sx=st.get('soul_x')
            if sx is not None and sx<0 and i%4==0:obs,*_=tap(env,'z',2)
        if not obs['state'].get('in_battle'):break
        obs,res=smart_turn(obs,'smart_spareextra'+str(attempt))
        log('spare extra',res,'hp',obs['state'].get('hp'))
        if (obs['state'].get('hp') or 0)<=0:break

st=obs['state']
log('FINAL inbattle',st.get('in_battle'),'hp',st.get('hp'),'plot',st.get('plot'),'kills',st.get('kills'),'gold',st.get('gold'))
save(obs,'smart_final')
print_state(st)
