import sys,time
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

# exact shaft climb from middle shelf
for d,h in [('left',15),('up',12),('left',12),('up',4),('left',12),('left',8),('left',8)]:
    st=mv(d,h)
    if st.get('py') and st['py']<200: break
print('afterclimb',obs['state'].get('px'),obs['state'].get('py'),obs['state'].get('room_name'))
# if upper, exit west door and re-enter to reset the floor state
st=obs['state']
if st.get('py') and st['py']<200:
    mv('down',6)
    for k in range(12):
        st=mv('left',10)
        if st.get('room_name')!='room_ruins10': break
    print('exitwest',st.get('px'),st.get('py'),st.get('room_name'))
    # re-enter east
    for k in range(8):
        st=mv('right',10)
        if st.get('room_name')=='room_ruins10': break
    print('reenter',st.get('px'),st.get('py'),st.get('room_name'))
# sprint route: east along solid lip, down one row, east before wall, down beneath wall, east to exit
route=[('right',55),('down',8),('right',42),('down',28),('right',90)]
print('startroute',obs['state'].get('px'),obs['state'].get('py'),obs['state'].get('room_name'))
for d,h in route:
    st=mv(d,h)
    print('route',d,st.get('px'),st.get('py'),st.get('room_name'),st.get('in_battle'))
    if st.get('room_name')!='room_ruins10': break
save(obs,'r10_reset_route_end')
print_state(obs['state'])
