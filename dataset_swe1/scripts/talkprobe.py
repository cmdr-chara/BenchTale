import sys,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import step
from battlectl import resolve_battle

def bc(env,obs):
    if obs['state'].get('in_battle'):
        obs,ok,t=resolve_battle(env,obs,prefer_flee=True,verbose=False)
        print('battle end hp',obs['state'].get('hp'),flush=True)
    return obs

def moveto(env,obs,tx,ty,maxit=120):
    for i in range(maxit):
        st=obs['state'];x,y=st.get('px'),st.get('py')
        if st.get('in_battle'):
            obs=bc(env,obs);continue
        if x is None: break
        if abs(x-tx)<=3 and abs(y-ty)<=3: break
        keys={}
        if x<tx-2:keys['right']=True
        elif x>tx+2:keys['left']=True
        if y<ty-2:keys['down']=True
        elif y>ty+2:keys['up']=True
        before=(x,y)
        obs,*_=step(env,keys,3)
        if (obs['state'].get('px'),obs['state'].get('py'))==before:
            for alt in [{'right':True},{'down':True},{'left':True},{'up':True}]:
                obs,*_=step(env,alt,3);obs=bc(env,obs)
                if (obs['state'].get('px'),obs['state'].get('py'))!=before:break
    return obs

def interact_capture(env,obs,face='up',maxpages=10):
    obs,*_=step(env,{face:True},2)
    obs,*_=step(env,{'z':True},3)
    obs,*_=step(env,{},30)
    texts=[]
    for i in range(maxpages):
        st=obs['state']
        head=str(st.get('msg','')).split('|||')[0]
        print('page',i,'dlg',st.get('dialogue'),'text',repr(head),flush=True)
        if st.get('dialogue'):
            if head not in texts:texts.append(head)
            # wait for typing then advance
            obs,*_=step(env,{},35)
            obs,*_=step(env,{'z':True},3)
        else:
            break
    return obs,texts
