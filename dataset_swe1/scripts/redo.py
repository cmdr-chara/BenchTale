"""Redo route helpers v2: faster walking, transition-aware."""
import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import step,tap,save,clean_msg
from osmenu import flee_battle

def pos(obs):return obs['state'].get('px'),obs['state'].get('py')

def in_any_battle(st):
    return st.get('in_battle') or st.get('room_name')=='room_battle' or st.get('room')==306

def checkbattle(env,obs,log=True):
    guard=0
    while in_any_battle(obs['state']) and guard<4:
        obs,ok,why=flee_battle(env,obs,verbose=False)
        if log:print('battle fled hp',obs['state'].get('hp'),ok,why,flush=True)
        guard+=1
    return obs

def goto(env,obs,tx,ty,maxit=220):
    it=0
    while it<maxit:
        obs=checkbattle(env,obs)
        st=obs['state'];x,y=st.get('px'),st.get('py')
        if x is None or y is None:
            # transition frames are free — do not count against budget
            obs,*_=step(env,{},3)
            continue
        it+=1
        if abs(x-tx)<=5 and abs(y-ty)<=5:return obs,True,it
        keys={}
        if x<tx-2:keys['right']=True
        elif x>tx+2:keys['left']=True
        if y<ty-2:keys['down']=True
        elif y>ty+2:keys['up']=True
        dist=((x-tx)**2+(y-ty)**2)**0.5
        hold=10 if dist>70 else 4
        before=(x,y);obs,*_=step(env,keys,hold)
        p=pos(obs)
        if p==before:
            esc=False
            for alt in [{'right':True,'up':True},{'right':True,'down':True},{'left':True,'up':True},{'left':True,'down':True},{'up':True},{'down':True},{'right':True},{'left':True}]:
                obs,*_=step(env,alt,4)
                p2=pos(obs)
                if p2[0] is not None and p2!=before:esc=True;break
            if not esc:return obs,False,it
    return obs,False,maxit

def advance_text(env,obs,maxit=40):
    for i in range(maxit):
        st=obs['state']
        if in_any_battle(st):return obs,'battle'
        if st.get('interact')==0 and st.get('dialogue')==0:return obs,'free'
        if i%3==0:obs,*_=tap(env,'z',2)
        else:obs,*_=step(env,{},20)
    return obs,'loop'
