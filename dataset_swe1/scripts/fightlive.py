"""Live fight continuation: screen-space dodging enemy turns."""
import sys,json
sys.path.insert(0,'runs/devin_swe1')
from stepper import step,tap,save,clean_msg
from fight_dogi import in_menu,in_box,raw_bullets,nav_grid
from osmenu import os_tap,os_main_index
from dodgescreen import decide

def screen_turn(env,obs,label):
    hp0=obs['state'].get('hp')
    logf=open(f'runs/devin_swe1/{label}.jsonl','w')
    decisions=0
    for i in range(600):
        st=obs['state']
        if not st.get('in_battle'):
            logf.close();return obs,'ended'
        if in_menu(st):
            print(label,'menu i',i,'hp',st.get('hp'),flush=True)
            logf.close();return obs,'menu'
        sx,sy=st.get('soul_x'),st.get('soul_y');bl=raw_bullets(st)
        if in_box(st) or bl:
            keys,why=decide(obs['screen'])
            hp=st.get('hp')
            logf.write(json.dumps({'i':i,'soul':[sx,sy],'hp':hp,'keys':list(keys),'why':why,'nblt':len(bl)})+'\n');logf.flush()
            obs,*_=step(env,keys,3)
            decisions+=1
            if decisions%40==0:print(label,'i',i,'hp',hp,'why',why,'keys',list(keys),flush=True)
            continue
        if sx is not None and sx<0:
            if i%3==0:obs,*_=tap(env,'z',2)
            else:obs,*_=step(env,{},2)
        else:
            obs,*_=step(env,{},2)
    logf.close();return obs,'loop'

def wait_menu(env,obs):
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
