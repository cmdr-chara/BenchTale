import sys,math
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle

def events(env,obs):
    st=obs['state']
    # encounter flash can lag in_battle by a step
    for _ in range(3):
        if st.get('in_battle'): break
        obs,*_=step(env,{})
        st=obs['state']
    if st.get('in_battle'):
        obs,ok,t=resolve_battle(env,obs,verbose=False)
    return obs

def axis_to(env,tx=None,ty=None,limit=80):
    obs=None
    for i in range(limit):
        if obs is None: st=env.ipc.read_state() or {}
        else: st=obs['state']
        if st.get('in_battle'):
            obs=events(env,obs or env._obs(st)); st=obs['state']
        x,y=st.get('px'),st.get('py')
        if x is None: return obs,False
        dx=(tx-x) if tx is not None else 0
        dy=(ty-y) if ty is not None else 0
        if abs(dx)<=2 and abs(dy)<=2: return obs,True
        keys={}; dist=0
        if abs(dx)>2:
            keys['right' if dx>0 else 'left']=True; dist=abs(dx)
        elif abs(dy)>2:
            keys['down' if dy>0 else 'up']=True; dist=abs(dy)
        hold=max(1,min(5,math.ceil(dist/3)))
        obs,*_=step(env,keys,hold)
    return obs,False

def scan():
    env,obs=connect()
    results=[]
    for ty in range(112,154,3):
        obs,ok1=axis_to(env,tx=125,ty=157)
        obs,ok2=axis_to(env,tx=125,ty=ty)
        st=obs['state']; sx,stx=st.get('px'),st.get('py')
        obs,*_=move(env,'right',hold=8)
        obs=events(env,obs)
        st2=obs['state']
        results.append((ty,sx,stx,st2.get('px'),st2.get('py'),st2.get('in_battle')))
        print('scan',results[-1],flush=True)
        if st2.get('dialogue'):
            print('dialogue stop'); break
    print('RESULTS')
    for r in results: print(r)
    print_state(obs['state'])
if __name__=='__main__': scan()
