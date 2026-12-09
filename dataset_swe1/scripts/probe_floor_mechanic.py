import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(obs):
    while obs['state'].get('in_battle'):
        obs,_,_=resolve_battle(env,obs,verbose=False)
    return obs
def mv(d,h):
    global obs
    obs,*_=move(env,d,hold=h); obs=clean(obs); return obs['state']
# exact return shaft
for d,h in [('left',15),('up',12),('left',12),('up',4),('left',12),('left',8),('left',8)]:
    st=mv(d,h)
    if st.get('py') and st['py']<200: break
print('climb',st.get('px'),st.get('py'),st.get('room_name'))
# reset through west door if top
if st.get('py') and st['py']<200:
    mv('down',6)
    for k in range(12):
        st=mv('left',10)
        if st.get('room_name')!='room_ruins10': break
    for k in range(8):
        st=mv('right',10)
        if st.get('room_name')=='room_ruins10': break
print('resetpos',st.get('px'),st.get('py'),st.get('room_name'))
# reproduce safe route to x308,y193, then wait motionless
for d,h in [('right',55),('down',8),('right',42),('down',28)]:
    st=mv(d,h)
print('probe_start',st.get('px'),st.get('py'),st.get('room_name'))
obs,*_=step(env,{},80); obs=clean(obs); st=obs['state']
print('after_wait80',st.get('px'),st.get('py'),st.get('room_name'))
save(obs,'r10_mechanic_probe')
print_state(st)
