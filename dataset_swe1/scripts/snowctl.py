"""Snowdin overworld/battle helpers, built from live observations only."""
import sys,math,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import step,tap,clean_msg
import battlectl
import toriel_smart2 as smart

def flee_battle(env,obs,max_iter=700,verbose=True):
    """Flee a normal encounter, dodging if the first escape fails."""
    tracker=smart.Tracker();lastframe=None;lasthp=None
    for i in range(max_iter):
        st=obs['state']
        if not st.get('in_battle'):
            return obs,True,'escaped-or-ended'
        hp=st.get('hp');sx=st.get('soul_x');sy=st.get('soul_y');cur=smart.parse(st);frame=st.get('frame')
        head=str(st.get('msg','')).split('|||')[0]
        if hp!=lasthp and verbose:
            print('battle hp',lasthp,'->',hp,'iter',i,'soul',sx,sy,'blt',len(cur),flush=True);lasthp=hp
        # if a mercy submenu is open, choose Flee (one row below Spare).
        if not cur and sx is not None and sy is not None and 240<=sy<=380 and 'Spare' in head and 'Flee' in head:
            if sy<295:
                obs,*_=step(env,{'down':True},2)
            obs,*_=tap(env,'z',3)
            if verbose:print('flee confirm iter',i,flush=True)
            continue
        inbox=sx is not None and sy is not None and 220<=sx<=425 and 190<=sy<=400 and not battlectl.in_main_menu(st)
        if cur or inbox:
            dt=max(3,min(14,(frame or 0)-(lastframe or (frame or 0)-7)))
            tracks=tracker.update(cur,dt) if cur else []
            if cur:
                score,dx,dy,nx,ny,mind,risk=smart.choose_dodge(st,tracks)
                keys={}
                if dx>0:keys['right']=True
                elif dx<0:keys['left']=True
                if dy>0:keys['down']=True
                elif dy<0:keys['up']=True
                obs,*_=step(env,keys,4 if keys else 1)
            else:obs,*_=step(env,{},1)
            lastframe=frame
            continue
        tracker=smart.Tracker();lastframe=None
        if battlectl.in_main_menu(st):
            obs,ok=battlectl.open_mercy(env,obs)
            if ok:
                # leave cursor positioning to the submenu branch next iteration
                continue
            obs,*_=step(env,{})
            continue
        if sx is not None and sx<0:
            obs,*_=tap(env,'z',2)
        else:
            obs,*_=step(env,{},1)
    return obs,False,'battle-loop-exhausted'

def walk(env,obs,keys_pred,max_iter=300,verbose=True):
    """Walk using keys_pred(state)->keys; handles dialogue and flees battles."""
    lastroom=None;lastplot=None
    for i in range(max_iter):
        st=obs['state'];room=st['room_name']
        if room!=lastroom or st.get('plot')!=lastplot:
            if verbose:print('CHANGE',lastroom,lastplot,'->',room,st.get('plot'),st.get('px'),st.get('py'),'objs',st.get('objs'),flush=True)
            lastroom=room;lastplot=st.get('plot')
        if st.get('in_battle'):
            obs,ok,why=flee_battle(env,obs,verbose=verbose)
            if verbose:print('battle result',ok,why,'hp',obs['state'].get('hp'),flush=True)
            if not ok:return obs,False,'battle'
            continue
        if st.get('dialogue'):
            if i%3==0:obs,*_=tap(env,'z',2)
            else:obs,*_=step(env,{})
            continue
        keys=keys_pred(st)
        obs,*_=step(env,keys,8)
        if verbose and i%20==0:print('tick',i,room,st.get('px'),st.get('py'),'plot',st.get('plot'),flush=True)
    return obs,True,'maxiter'
