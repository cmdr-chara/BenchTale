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
    st=obs['state']; return (st.get('px'),st.get('py'),st.get('room_name'))
# climb leaf pile: mostly up, wiggle horizontally if stuck
last=None
for i in range(140):
    st=obs['state']; y=st.get('py') or 999
    if y<=483: break
    before=(st.get('px'),y)
    mv('up',4)
    st=obs['state']
    if (st.get('px'),st.get('py'))==before:
        mv('left' if i%2 else 'right',4)
print('afterclimb',pos(),flush=True)
# get to shelf/shaft mouth, then ride shaft upward
# first make progress leftwards, using small vertical wiggles if blocked
for i in range(100):
    st=obs['state']; x=st.get('px') or 999
    if x<=184: break
    before=(x,st.get('py'))
    mv('left',4)
    st=obs['state']
    if (st.get('px'),st.get('py'))==before:
        mv('up' if i%2 else 'down',3)
print('nearshaft',pos(),flush=True)
for k in range(10):
    mv('left',8)
    if (obs['state'].get('py') or 999)<200: break
print('top',pos(),flush=True)
save(obs,'before_upper_sign')
# try upper wall plaque/sign around x120-180,y82-100
# scan x positions, face up and press z
for x in [167,150,130,110,90,120,140]:
    # coarse align x using horizontal moves
    for _ in range(40):
        st=obs['state']; xx=st.get('px') or 0
        if abs(xx-x)<=2: break
        mv('right' if xx<x else 'left',3)
    mv('up',2)
    mv('z',3)
    st=obs['state']
    print('signtry',x,st.get('px'),st.get('py'),st.get('dialogue'),repr((st.get('msg') or '')[-100:]),flush=True)
    if st.get('dialogue'):
        save(obs,'upper_sign_dialogue')
        break
print('end',pos(),obs['state'].get('dialogue'),flush=True)
