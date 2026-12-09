import sys,math,json,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,save,clean_msg,print_state
from redo import goto,advance_text,pos,checkbattle,in_any_battle
from osmenu import os_tap,os_main_index
from fight_dogi import in_menu,in_box,raw_bullets,nav_grid,CHECK,PET,RESNIFF,ROLL

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def log(*a):print(*a,flush=True)
log('=== cont start hp',obs['state'].get('hp'),'pos',pos(obs),'plot',obs['state'].get('plot'))
route=[(220,430),(260,420),(282,399),(303,378),(300,405),(340,405),(447,402)]
trig=False
for p in route:
    done=False
    for retry in range(6):
        obs,ok,n=goto(env,obs,*p)
        log('goto',p,'r',retry,ok,pos(obs),'hp',obs['state'].get('hp'))
        if ok:done=True;break
        if obs['state'].get('interact')==1:break
    if obs['state'].get('interact')==1:
        log('TRIGGER');trig=True;break
    if not done:log('PATHFAIL',p);save(obs,'cont_pathfail');sys.exit(1)
save(obs,'cont_trigger')
for i in range(60):
    st=obs['state']
    if st.get('in_battle'):break
    if i%3==0:obs,*_=tap(env,'z',2)
    else:obs,*_=step(env,{},20)
log('inbattle',obs['state'].get('in_battle'),'hp',obs['state'].get('hp'))
exec(open('runs/devin_swe1/dogi_fight_phase.py').read())
