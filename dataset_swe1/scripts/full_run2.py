"""Pipeline v2: verified switch press + descent + Dogi fight."""
import sys,math,json,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,save,clean_msg,print_state
from redo import goto,advance_text,pos,checkbattle
from osmenu import os_tap,os_main_index
from fight_dogi import in_menu,in_box,raw_bullets,nav_grid,CHECK,PET,RESNIFF,ROLL

env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def log(*a):print(*a,flush=True)

# phase 1: east to snowpuzz
log('=== v2 phase1 hp',obs['state'].get('hp'))
obs,r=advance_text(env,obs)
for p in [(250,140),(295,140)]:
    obs,ok,n=goto(env,obs,*p)
    log('goto',p,ok,pos(obs))
obs,*_=step(env,{'right':True},35)
log('room',obs['state']['room_name'],pos(obs))

# phase 2: verified switch press
for attempt in range(8):
    if obs['state'].get('plot',0)>=49:break
    obs,ok,n=goto(env,obs,398,144)
    log('switch attempt',attempt,'goto',ok,pos(obs),'plot',obs['state'].get('plot'))
    if not ok:continue
    obs,r=advance_text(env,obs)
    if r=='battle':continue
    obs,*_=step(env,{'up':True},1)
    obs,*_=tap(env,'z',2)
    obs,*_=step(env,{},20)
    log('  z pressed plot',obs['state'].get('plot'),'d',obs['state'].get('dialogue'))
    obs,r=advance_text(env,obs)
log('switch final plot',obs['state'].get('plot'))
if obs['state'].get('plot',0)<49:
    log('SWITCH FAILED ABORT');save(obs,'v2_switchfail');sys.exit(1)

# phase 3: descent with extra waypoints
route=[(180,150),(160,186),(100,186),(100,250),(152,340),(130,360),(130,460),(144,468),(180,450),(200,440),(220,430),(260,420),(282,399),(303,378),(300,405),(340,405),(447,402)]
for p in route:
    obs,ok,n=goto(env,obs,*p)
    log('goto',p,ok,pos(obs),'hp',obs['state'].get('hp'))
    if not ok:
        log('STUCK ABORT',pos(obs));save(obs,'v2_stuck');sys.exit(1)
    if obs['state'].get('interact')==1:
        log('TRIGGER');break
save(obs,'v2_trigger')

# phase 4: cutscene
for i in range(60):
    st=obs['state']
    if st.get('in_battle'):break
    if i%3==0:obs,*_=tap(env,'z',2)
    else:obs,*_=step(env,{},20)
log('inbattle',obs['state'].get('in_battle'),'hp',obs['state'].get('hp'))

# phase 5: fight (same helpers as full_run)
exec(open('runs/devin_swe1/dogi_fight_phase.py').read())
