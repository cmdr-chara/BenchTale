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
def recover_top():
    if (obs['state'].get('py') or 0)<=130: return
    for _ in range(100):
        x=obs['state'].get('px')
        if x is None or x<=241: break
        mv('left',4)
    mv('up',55); print('climbup',pos(),flush=True)
    for i in range(3):
        mv({'left':True,'up':True},55); print('climbdiag',i,pos(),flush=True)
        if (obs['state'].get('py') or 999)<130: break

def east_lip():
    # Move along the top lip but stop around x300, deliberately short of the wall.
    for _ in range(100):
        x=obs['state'].get('px')
        if x is None: break
        if x>=300: break
        mv('right',4)
    # tap toward x335-ish but never use plain right once within wall range
    while (obs['state'].get('px') or 0)<332:
        mv('right',3)
    print('approach',pos(),flush=True)
    # one diagonal approach into the exact corner, mimicking the successful run
    for i in range(3):
        mv({'right':True,'up':True},20)
        print('diagcorner',i,pos(),flush=True)
        if (obs['state'].get('px'),obs['state'].get('py'))==(341,79): return True
    return False
print('start',pos(),flush=True)
recover_top(); print('top',pos(),flush=True)
ok=east_lip(); print('cornerok',ok,pos(),flush=True)
save(obs,'corner2_before')
for i in range(6):
    mv({'down':True,'right':True},15)
    print('crossdiag',i,pos(),flush=True)
    save(obs,'corner2_cross'+str(i))
    if obs['state'].get('room_name')!='room_ruins10': break
for i in range(3):
    if obs['state'].get('room_name')!='room_ruins10': break
    mv({'right':True,'up':True},15)
    print('exitpush',i,pos(),flush=True)
print('final',pos(),flush=True)
print_state(obs['state'])
