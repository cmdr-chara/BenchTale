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
    if isinstance(d,dict): keys=d
    else: keys={d:True}
    obs,*_=step(env,keys,h); obs=clean(obs); return obs['state']
def pos():
    st=obs['state']; return (st.get('px'),st.get('py'),st.get('room_name'))
def gx(tx):
    for _ in range(100):
        st=obs['state']; x=st.get('px')
        if x is None or abs(x-tx)<=2 or st.get('room_name')!='room_ruins10': return
        mv('right' if x<tx else 'left',3)
def gy(ty):
    for _ in range(100):
        st=obs['state']; y=st.get('py')
        if y is None or abs(y-ty)<=2 or st.get('room_name')!='room_ruins10': return
        mv('down' if y<ty else 'up',3)
# Recovery based on the leaf-pocket west shaft: get to x239-250, then diagonal up-left.
gx(242)
print('preclimb',pos(),flush=True)
mv({'up':True,'left':True},50)
print('shaftmid',pos(),flush=True)
mv('left',50)
print('topish',pos(),flush=True)
# if not fully top, alternate left/up shaft pressure
for i in range(8):
    if (obs['state'].get('py') or 999)<130: break
    mv({'up':True,'left':True},20)
print('top',pos(),flush=True)
# aim for the small western hole at about (238,138)
gx(238); gy(138)
print('athole',pos(),flush=True)
# step down/right into it if needed, then let the fall resolve
for keys in [{'down':True},{'down':True,'right':True},{'right':True}]:
    mv(keys,10)
    print('holepush',pos(),flush=True)
    if (obs['state'].get('py') or 0)>180: break
for i in range(10):
    mv({},15)
    print('fallwait',pos(),flush=True)
save(obs,'solution_fall_land')
print_state(obs['state'])
