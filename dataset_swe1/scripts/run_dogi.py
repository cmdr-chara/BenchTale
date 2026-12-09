import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,save,clean_msg
from osmenu import os_tap,os_main_index
from fight_dogi import enemy_turn,do_act,in_menu,CHECK,PET,RESNIFF,ROLL

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)

# advance cutscene into battle
print('advancing cutscene',flush=True)
for i in range(60):
    st=obs['state']
    if st.get('in_battle'):break
    if i%3==0:obs,*_=tap(env,'z',2)
    else:obs,*_=step(env,{},20)
print('inbattle',obs['state'].get('in_battle'),'hp',obs['state'].get('hp'),flush=True)

def wait_menu(obs):
    for i in range(120):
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

rounds=[
    ('roll',0,ROLL,'dodge'),
    ('resniff',0,RESNIFF,'still'),
    ('pet_dogamy',0,PET,'adaptive'),
    ('pet_dogaressa',1,PET,'adaptive'),
]
for name,dog,actpos,mode in rounds:
    obs,ok=wait_menu(obs)
    if not ok:
        print(name,'no menu! inbattle',obs['state'].get('in_battle'),'hp',obs['state'].get('hp'),flush=True)
        save(obs,'dogi_nomenu_'+name)
        break
    print('=== round',name,'hp',obs['state'].get('hp'),flush=True)
    obs=do_act(env,obs,dog,actpos,name)
    hp_before=obs['state'].get('hp')
    obs,res=enemy_turn(env,obs,mode,name)
    print(name,'turn end',res,'hp',hp_before,'->',obs['state'].get('hp'),flush=True)
    save(obs,'dogi_after_'+name)
    if (obs['state'].get('hp') or 0)<=0:
        print('DIED in',name,flush=True);break
    if not obs['state'].get('in_battle'):
        print('battle ended early after',name,flush=True);break

# spare phase
if obs['state'].get('in_battle') and (obs['state'].get('hp') or 0)>0:
    for attempt in range(6):
        obs,ok=wait_menu(obs)
        if not ok:break
        print('spare attempt',attempt,'hp',obs['state'].get('hp'),'msg',repr(clean_msg(obs['state'].get('msg','')).split('|||')[0][:120]),flush=True)
        obs,ok=os_main_index(env,obs,3)
        obs,*_=tap(env,'z',2)
        obs,*_=step(env,{},8)
        st=obs['state']
        print('mercy submenu',repr(clean_msg(st.get('msg','')).split('|||')[0][:160]),'soul',st.get('soul_x'),st.get('soul_y'),flush=True)
        # cursor on Spare at top; press z
        obs,*_=tap(env,'z',2)
        for i in range(60):
            obs,*_=step(env,{},6)
            st=obs['state']
            if not st.get('in_battle'):
                print('SPARED! battle over hp',st.get('hp'),flush=True);break
            if in_menu(st):break
            sx=st.get('soul_x')
            if sx is not None and sx<0 and i%3==0:obs,*_=tap(env,'z',2)
        if not obs['state'].get('in_battle'):break
        head=clean_msg(obs['state'].get('msg','')).split('|||')[0]
        print('spare result head',repr(head[:150]),flush=True)
        if 'minds' in head or 'expanded' in head:continue
        # otherwise survive the extra turn adaptively
        obs,res=enemy_turn(env,obs,'adaptive','extra')
        print('extra turn',res,'hp',obs['state'].get('hp'),flush=True)
        if (obs['state'].get('hp') or 0)<=0:break

st=obs['state']
print('FINAL inbattle',st.get('in_battle'),'hp',st.get('hp'),'plot',st.get('plot'),'kills',st.get('kills'),flush=True)
save(obs,'dogi_final')
