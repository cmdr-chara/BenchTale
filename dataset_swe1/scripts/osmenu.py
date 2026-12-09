"""OS-key battle menu helpers: bridge arrows do not reach Undertale menu navigation."""
import time,math
from undertale_bench.ipc import _focus_game,_os_key
from stepper import step,tap

def os_tap(env,key,hold=0.055,gap=0.10):
    env.resume();time.sleep(0.03);_focus_game()
    _os_key(key,True);time.sleep(hold);_os_key(key,False);time.sleep(gap)
    env.pause()

def os_main_index(env,obs,index):
    xs=[40,193,353,508]
    for _ in range(10):
        st=obs['state'];sx=st.get('soul_x');sy=st.get('soul_y')
        if sx is None or sy is None or sy<420:return obs,False
        cur=min(range(4),key=lambda i:abs(xs[i]-sx))
        if cur==index:return obs,True
        key='right' if sx<xs[index]-10 else 'left'
        os_tap(env,key)
        st=env.ipc.wait_state();obs=env._obs(st)
    return obs,False

def dodge_keys(sx,sy,blt):
    """Pick movement keys to increase distance from threatening bullets."""
    if sx is None or sy is None or not blt:return {}
    # only bullets within 70px matter
    threats=[(bx,by) for bx,by in blt if (bx-sx)**2+(by-sy)**2<70**2]
    if not threats:return {}
    # repulsive vector sum, weighted by inverse distance
    rx=ry=0.0
    for bx,by in threats:
        dx,dy=sx-bx,sy-by
        d2=dx*dx+dy*dy+1.0
        rx+=dx/d2;ry+=dy/d2
    keys={}
    # stay inside box approx x 245-385, y 220-400
    if rx>0.0001 and sx<380:keys['right']=True
    elif rx<-0.0001 and sx>250:keys['left']=True
    if ry>0.0001 and sy<395:keys['down']=True
    elif ry<-0.0001 and sy>225:keys['up']=True
    return keys

def flee_battle(env,obs,max_iter=600,verbose=True):
    for i in range(max_iter):
        st=obs['state']
        if not st.get('in_battle'):return obs,True,'escaped'
        sx,sy=st.get('soul_x'),st.get('soul_y')
        bl=st.get('blt') or []
        if verbose and i%20==0:print('osflee',i,'hp',st.get('hp'),'soul',sx,sy,'blt',len(bl),flush=True)
        in_box=(sx is not None and sy is not None and 200<=sx<=430 and 190<=sy<=410)
        if in_box and (bl or st.get('myfight')==0 and not (sy and sy>=420)):
            keys=dodge_keys(sx,sy,bl)
            obs,*_=step(env,keys,2)
            continue
        if bl:
            obs,*_=step(env,{},2)
            continue
        if sy is not None and sy>=420:
            obs,ok=os_main_index(env,obs,3)
            if ok:
                obs,*_=tap(env,'z',2)
            continue
        head=str(st.get('msg','') or '')
        if sx is not None and sy is not None and 260<=sy<=330:
            if 'Spare' in head and 'Flee' in head:
                if sy<305:os_tap(env,'down')
                st=env.ipc.wait_state();obs=env._obs(st)
                obs,*_=tap(env,'z',2)
                continue
            obs,*_=tap(env,'x',2)
            continue
        if sx is not None and sx<0:
            if i%3==0:obs,*_=tap(env,'z',2)
            else:obs,*_=step(env,{},2)
            continue
        obs,*_=step(env,{},2)
    return obs,False,'loop'
