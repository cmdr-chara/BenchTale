import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
    while o['state'].get('in_battle'):
        o,_,_=resolve_battle(env,o,verbose=False)
    return o
def st(): return obs['state']
def mv(d,h):
    global obs
    obs,*_=move(env,d,hold=h); obs=clean(obs); return st()
def gx(target,maxsteps=80):
    for _ in range(maxsteps):
        x=st().get('px')
        if x is None or abs(x-target)<=2: break
        mv('right' if x<target else 'left',4)
def gy(target,maxsteps=80):
    for _ in range(maxsteps):
        y=st().get('py')
        if y is None or abs(y-target)<=2: break
        mv('down' if y<target else 'up',4)
def pos(): return (st().get('px'),st().get('py'),st().get('room_name'))
# known leaf-maze recovery route, coordinate guided
for tx,ty in [(281,623),(281,551),(251,551),(251,521),(242,521),(242,491),(212,491),(212,482),(182,482)]:
    gx(tx); gy(ty)
print('premouth',pos())
# press left through shaft
for k in range(8):
    mv('left',8)
    if st().get('py') and st()['py']<200: break
print('top',pos())
# reset room via west door if top
if st().get('py') and st()['py']<200:
    mv('down',6)
    for k in range(15):
        mv('left',8)
        if st().get('room_name')!='room_ruins10': break
    for k in range(10):
        mv('right',8)
        if st().get('room_name')=='room_ruins10': break
print('reset',pos())
# route to prior decision point x308,y193
for d,h in [('right',55),('down',8),('right',42),('down',28)]: mv(d,h)
print('probe_start',pos())
# wait: does the floor collapse under a stationary player?
obs,*_=step(env,{},80); obs=clean(obs)
print('after_wait',pos())
save(obs,'r10_mech2')
print_state(st())
