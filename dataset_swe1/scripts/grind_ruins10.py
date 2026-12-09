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
def gx(tx,limit=120):
    for _ in range(limit):
        st=obs['state']; x=st.get('px')
        if x is None or abs(x-tx)<=2 or st.get('room_name')!='room_ruins10': return
        mv('right' if x<tx else 'left',4)
def up_shaft():
    # climb the big western leaf pile and shaft using the route proven by repeated play.
    # First get near x239-242 in the pocket/corridor.
    gx(241)
    # direct upward pressure climbs the pile; repeat even if battles interrupt
    mv('up',55)
    print('climb1',pos(),flush=True)
    mv({'left':True,'up':True},55)
    print('climb2',pos(),flush=True)
    mv({'left':True,'up':True},55)
    print('climb3',pos(),flush=True)
    # sometimes one extra diagonal/left pulse is needed to finish the shaft
    if (obs['state'].get('py') or 999)>130:
        mv({'left':True,'up':True},55)
    print('top?',pos(),flush=True)

def cross_once():
    # Walk east on the top lip, then take the proven diagonal line through the floor field.
    gx(341)
    print('at341',pos(),flush=True)
    for i in range(4):
        mv({'down':True,'right':True},15)
        print('diag',i,pos(),flush=True)
        if obs['state'].get('room_name')!='room_ruins10': return True
    for i in range(2):
        mv({'right':True,'up':True},15)
        print('exitdiag',i,pos(),flush=True)
        if obs['state'].get('room_name')!='room_ruins10': return True
    return obs['state'].get('room_name')!='room_ruins10'

for attempt in range(1,10):
    print('ATTEMPT',attempt,'start',pos(),flush=True)
    if cross_once():
        print('SUCCESS roomchange',pos(),flush=True); break
    # let any fall finish briefly
    mv({},30)
    print('fallen',pos(),flush=True)
    # return west to big-pile climb lane. Try left even through the under-wall corridor/bottom.
    gx(241)
    print('beforeshaft',pos(),flush=True)
    up_shaft()
    if (obs['state'].get('py') or 999)<130:
        continue
    print('recovery uncertain',pos(),flush=True)
else:
    print('gaveup',pos(),flush=True)
save(obs,'grind_ruins10_end')
print_state(obs['state'])
