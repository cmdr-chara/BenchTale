"""Reconnaissance-heavy enemy turn survivor: logs bullets, classifies, adaptive dodge."""
import sys,math,json
sys.path.insert(0,'runs/devin_swe1')
from stepper import step,tap,save,clean_msg
import toriel_smart2 as smart
from fight_dogi import raw_bullets,in_menu,in_box,choose_dodge

def recon_turn(env,obs,label,logfile):
    tracker=smart.Tracker();lastframe=None
    hp0=obs['state'].get('hp')
    mode='unknown'
    fout=open(logfile,'w')
    shotdone=False
    for i in range(500):
        st=obs['state']
        if not st.get('in_battle'):
            fout.close();return obs,'ended'
        if in_menu(st):
            print(label,'menu i',i,'hp',st.get('hp'),flush=True)
            fout.close();return obs,'menu'
        sx,sy=st.get('soul_x'),st.get('soul_y');bl=raw_bullets(st);frame=st.get('frame')
        if in_box(st) or bl:
            if bl:
                fout.write(json.dumps({'i':i,'frame':frame,'soul':[sx,sy],'hp':st.get('hp'),'blt':bl})+'\n');fout.flush()
                if not shotdone:
                    save(obs,label+'_shot');shotdone=True
                # classify: few bullets = axes, many = hearts/streams
                if mode=='unknown':
                    mode='axes' if len(bl)<=3 else 'many'
                    print(label,'classified',mode,'n',len(bl),flush=True)
            dodge = (mode=='axes')
            if mode=='many':
                # stand still unless hp dropping
                if (st.get('hp') or 0)<(hp0 or 0):dodge=True
            if dodge and bl:
                dt=max(2,min(10,(frame or 0)-(lastframe or (frame or 0)-7)))
                tracks=tracker.update(bl,dt)
                if tracks:
                    score,dx,dy=choose_dodge(st,tracks)
                    keys={}
                    if dx>0:keys['right']=True
                    elif dx<0:keys['left']=True
                    if dy>0:keys['down']=True
                    elif dy<0:keys['up']=True
                    obs,*_=step(env,keys,4 if keys else 1)
                else:
                    obs,*_=step(env,{},1)
                lastframe=frame
            else:
                obs,*_=step(env,{},2)
                if bl and mode=='axes':lastframe=frame
            if i%50==0:print(label,'i',i,'mode',mode,'hp',st.get('hp'),'blt',len(bl),flush=True)
            continue
        if sx is not None and sx<0:
            if i%3==0:obs,*_=tap(env,'z',2)
            else:obs,*_=step(env,{},2)
        else:
            obs,*_=step(env,{},2)
    fout.close();return obs,'loop'
