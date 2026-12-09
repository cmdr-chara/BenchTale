import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
    while o['state'].get('in_battle'):
        o,_,_=resolve_battle(env,o,verbose=False)
    return o
def mv(d,h):
    global obs
    obs,*_=move(env,d,hold=h); obs=clean(obs); return obs['state']
def pos():
    st=obs['state']; return (st.get('px'),st.get('py'),st.get('room_name'))
# shaft mouth then ride up
for i in range(80):
    x=obs['state'].get('px') or 999
    if x<=184: break
    before=(x,obs['state'].get('py'))
    mv('left',4)
    if (obs['state'].get('px'),obs['state'].get('py'))==before: mv('up' if i%2 else 'down',3)
for k in range(8):
    mv('left',8)
    if (obs['state'].get('py') or 999)<200: break
print('top',pos(),flush=True)
# known entry route to safe c0/r0 area
for d,h in [('down',7),('right',15),('down',8),('right',43),('down',28)]:
    st=mv(d,h); print('enter',d,st.get('px'),st.get('py'),flush=True)
# align y210, then scan east slowly
for d,h in [('up',8),('right',1)]:
    st=mv(d,h); print('align',d,st.get('px'),st.get('py'),flush=True)
res=[]
for i in range(35):
    obs,*_=move(env,'right',hold=1); obs=clean(obs)
    st=obs['state']; res.append((st.get('px'),st.get('py')))
    if (st.get('py') or 0)>300: break
print('scan210',res,flush=True)
save(obs,'lane210_result')
print_state(obs['state'])
