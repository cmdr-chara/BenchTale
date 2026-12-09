import sys,math,json,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,save,clean_msg,print_state
from redo import goto,advance_text,pos,checkbattle,in_any_battle
from osmenu import os_tap,os_main_index
from fight_dogi import in_menu,in_box,raw_bullets,nav_grid,CHECK,PET,RESNIFF,ROLL

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def log(*a):print(*a,flush=True)
log('=== v3 start hp',obs['state'].get('hp'),'pos',pos(obs),'plot',obs['state'].get('plot'))

# wherever we are in snowpuzz: reach the top corridor first, then the switch
obs,r=advance_text(env,obs)
# exit spaghetti room east into snowpuzz if needed
if obs['state'].get('room_name')=='room_tundra_spaghetti':
    for p in [(250,140),(295,140)]:
        for retry in range(4):
            obs,ok,n=goto(env,obs,*p)
            log('goto',p,'r',retry,ok,pos(obs))
            if ok:break
    obs,*_=step(env,{'right':True},35)
    log('room after east exit',obs['state']['room_name'],pos(obs))
if obs['state'].get('plot',0)<49:
    for p in [(119,186),(119,150),(180,150),(300,150),(395,144)]:
        done=False
        for retry in range(5):
            obs,ok,n=goto(env,obs,*p)
            log('goto',p,'r',retry,ok,pos(obs),'hp',obs['state'].get('hp'))
            if ok:done=True;break
        if not done:log('PATHFAIL',p);save(obs,'v3_pathfail');sys.exit(1)
    # press switch with verification
    for attempt in range(8):
        if obs['state'].get('plot',0)>=49:break
        obs,r=advance_text(env,obs)
        if r=='battle':continue
        obs,*_=step(env,{'up':True},1)
        obs,*_=tap(env,'z',2)
        obs,*_=step(env,{},20)
        log('switch z attempt',attempt,'plot',obs['state'].get('plot'))
        obs,r=advance_text(env,obs)
    log('switch final plot',obs['state'].get('plot'))
    if obs['state'].get('plot',0)<49:
        log('SWITCH FAIL ABORT');save(obs,'v3_switchfail');sys.exit(1)

# descent
route=[(300,150),(160,186),(100,186),(100,250),(152,340),(130,360),(130,460),(144,468),(180,450),(200,440),(220,430),(260,420),(282,399),(303,378),(300,405),(340,405),(447,402)]
for p in route:
    done=False
    for retry in range(5):
        obs,ok,n=goto(env,obs,*p)
        log('goto',p,'r',retry,ok,pos(obs),'hp',obs['state'].get('hp'))
        if ok:done=True;break
    if not done:log('PATHFAIL',p);save(obs,'v3_pathfail2');sys.exit(1)
    if obs['state'].get('interact')==1:
        log('TRIGGER');break
save(obs,'v3_trigger')

# cutscene
for i in range(60):
    st=obs['state']
    if st.get('in_battle'):break
    if i%3==0:obs,*_=tap(env,'z',2)
    else:obs,*_=step(env,{},20)
log('inbattle',obs['state'].get('in_battle'),'hp',obs['state'].get('hp'))

exec(open('runs/devin_swe1/dogi_fight_phase.py').read())
