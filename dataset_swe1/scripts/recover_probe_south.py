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
def raw(keys,h):
    global obs
    obs,*_=step(env,keys,h); obs=clean(obs); return obs['state']
def pos():
    st=obs['state']; return (st.get('px'),st.get('py'),st.get('room_name'))
# finish falling
for _ in range(20):
    if (obs['state'].get('py') or 0)<500: break
    raw({},8)
# climb leaf pile with up+wiggle
for i in range(140):
    y=obs['state'].get('py') or 999
    if y<=483: break
    before=(obs['state'].get('px'),y)
    mv('up',4)
    if (obs['state'].get('px'),obs['state'].get('py'))==before:
        mv('left' if i%2 else 'right',4)
print('afterclimb',pos(),flush=True)
# west to shaft mouth
for i in range(110):
    x=obs['state'].get('px') or 999
    if x<=184: break
    before=(x,obs['state'].get('py'))
    mv('left',4)
    if (obs['state'].get('px'),obs['state'].get('py'))==before:
        mv('up' if i%2 else 'down',3)
print('nearshaft',pos(),flush=True)
for k in range(10):
    mv('left',8)
    if (obs['state'].get('py') or 999)<200: break
print('top',pos(),flush=True)
# enter via known safe route and then probe south down c0 as far as possible
for d,h in [('down',7),('right',15),('down',8),('right',43),('down',28),('down',14),('down',14),('down',14),('down',14)]:
    st=mv(d,h)
    print('route',d,st.get('px'),st.get('py'),st.get('room_name'),flush=True)
    if (st.get('py') or 0)>430: break
save(obs,'south_column_probe')
print_state(obs['state'])
