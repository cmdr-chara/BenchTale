import sys,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,save,print_state,clean_msg
import battlectl

env,obs=connect()
prevbul=[];spares=0;lastsig=None
for i in range(360):
    st=obs['state']
    if not st.get('in_battle'):
        print('BATTLE_END iter',i,'spares',spares,'hp',st.get('hp'),'plot',st.get('plot'),'room',st.get('room_name'),flush=True)
        break
    hp=st.get('hp'); sx=st.get('soul_x'); sy=st.get('soul_y'); bl=battlectl.parse_bullets(st)
    sig=(bool(bl),battlectl.in_main_menu(st),hp,len(bl))
    if sig!=lastsig or i%20==0:
        print('iter',i,'hp',hp,'soul',sx,sy,'blt',len(bl),'spares',spares,'msg',repr(clean_msg(st.get('msg',''))[:90]),flush=True)
        lastsig=sig
    if hp is not None and hp<=8:
        print('LOW_HP_STOP',hp,'iter',i,'spares',spares,flush=True)
        save(obs,'toriel_lowhp')
        break
    if bl or (battlectl.in_bullet_box(st) and not battlectl.in_main_menu(st)):
        obs,prevbul,keys=battlectl.dodge_once(env,obs,prevbul,verbose=False)
        continue
    if battlectl.in_main_menu(st):
        obs,ok=battlectl.open_main(env,obs,3)
        head=str(obs['state'].get('msg','')).split('|||')[0]
        if ok and 'Spare' in head:
            obs,*_=tap(env,'z',3)
            spares+=1
            print('SPARE_TRIED',spares,'hp',hp,'iter',i,flush=True)
        else:
            print('mercy open fail',ok,repr(head[:100]),flush=True)
            obs,*_=step(env,{})
        continue
    # transition/text/attack setup: simply let time pass; Toriel attacks auto-start/end.
    obs,*_=step(env,{},3)
else:
    print('LOOP_EXHAUSTED',flush=True)
save(obs,'toriel_loop_end')
print_state(obs['state'])
