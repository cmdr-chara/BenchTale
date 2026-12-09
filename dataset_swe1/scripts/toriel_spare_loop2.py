import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,tap,save,print_state,clean_msg
import battlectl

def use_first_item(env,obs):
    obs,ok=battlectl.open_main(env,obs,2)
    head=str(obs['state'].get('msg','')).split('|||')[0]
    print('item open',ok,repr(head[:120]),flush=True)
    if ok and ('MnstrCndy' in head or 'Pie' in head):
        obs,*_=tap(env,'z',3)
        return obs,True
    return obs,False

env,obs=connect()
prevbul=[];spares=3;items_used=0;lasthp=obs['state'].get('hp')
for i in range(420):
    st=obs['state']
    if not st.get('in_battle'):
        print('BATTLE_END iter',i,'spares',spares,'hp',st.get('hp'),'plot',st.get('plot'),'room',st.get('room_name'),flush=True)
        break
    hp=st.get('hp'); sx=st.get('soul_x'); sy=st.get('soul_y'); bl=battlectl.parse_bullets(st)
    if hp!=lasthp:
        print('HPCHANGE',lasthp,'->',hp,'iter',i,'soul',sx,sy,'blt',len(bl),flush=True);lasthp=hp
    if i%25==0:
        print('iter',i,'hp',hp,'soul',sx,sy,'blt',len(bl),'spares',spares,'items',st.get('items_csv'),repr(clean_msg(st.get('msg',''))[:70]),flush=True)
    # emergency candy at the menu only; pie already used.
    if battlectl.in_main_menu(st) and hp is not None and hp<=8 and items_used<2:
        obs,ok=use_first_item(env,obs)
        if ok:
            items_used+=1
            print('CANDY_USED',items_used,'at hp',hp,flush=True)
        else:
            print('CANDY_FAILED',flush=True)
        continue
    if bl or (battlectl.in_bullet_box(st) and not battlectl.in_main_menu(st) and sx is not None and sx>=0):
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
            print('mercy open fail',ok,repr(head[:90]),flush=True)
            obs,*_=step(env,{})
        continue
    # negative/offscreen soul means battle text is up; advance it. Otherwise wait.
    if sx is not None and sx<0:
        obs,*_=tap(env,'z',2)
    else:
        obs,*_=step(env,{},3)
else:
    print('LOOP_EXHAUSTED',flush=True)
save(obs,'toriel_loop2_end')
print_state(obs['state'])
