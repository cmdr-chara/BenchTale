import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
    while o['state'].get('in_battle'):
        o,_,_=resolve_battle(env,o,verbose=False)
    return o
def mv(keys,h):
    global obs
    if isinstance(keys,str): keys={keys:True}
    obs,*_=step(env,keys,h); obs=clean(obs); return obs['state']
def pos():
    st=obs['state'];return (st.get('px'),st.get('py'),st.get('room_name'),st.get('hp'))
print('start',pos(),flush=True)
# if below, recover with known climb route
if (obs['state'].get('py') or 0)>130:
    # west to pile lane, then climb
    for _ in range(80):
        x=obs['state'].get('px')
        if x is None or x<=241: break
        mv('left',4)
    mv('up',55); print('climb1',pos(),flush=True)
    for i in range(3):
        mv({'left':True,'up':True},55); print('climbdiag',i,pos(),flush=True)
        if (obs['state'].get('py') or 999)<130: break
# go east along top lip until stopped near x338-341
for _ in range(100):
    x,y=obs['state'].get('px'),obs['state'].get('py')
    if x is None or obs['state'].get('room_name')!='room_ruins10': raise SystemExit('bad room')
    if x>=338: break
    mv('right',4)
print('lipraw',pos(),flush=True)
# jam into the exact upper-right corner: this y=79 alignment is the crucial part
for i in range(8):
    mv({'right':True,'up':True},20)
    print('cornerpush',i,pos(),flush=True)
    x,y=obs['state'].get('px'),obs['state'].get('py')
    if x==341 and y==79: break
save(obs,'corner_before_cross')
# now repeat the successful diagonal exactly; do not stop early even if y rises quickly
for i in range(6):
    mv({'down':True,'right':True},15)
    print('crossdiag',i,pos(),flush=True)
    save(obs,'crossdiag'+str(i))
    if obs['state'].get('room_name')!='room_ruins10': break
for i in range(3):
    if obs['state'].get('room_name')!='room_ruins10': break
    mv({'right':True,'up':True},15)
    print('exitpush',i,pos(),flush=True)
    save(obs,'exitpush'+str(i))
print('final',pos(),flush=True)
print_state(obs['state'])
