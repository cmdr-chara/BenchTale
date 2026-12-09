import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
 while o['state'].get('in_battle'):o,_,_=resolve_battle(env,o,verbose=False)
 return o
def mv(keys,h,label):
 global obs
 if isinstance(keys,str):keys={keys:True}
 obs,*_=step(env,keys,h);obs=clean(obs);st=obs['state'];print(label,(st.get('px'),st.get('py'),st.get('room_name'),st.get('plot')),flush=True)
# replicate prior exactly from room12A east side: rise to y102, exit right, reenter center, then go left
for i in range(4):mv('up',8,'up'+str(i))
for i in range(6):mv('right',15,'rightout'+str(i))
for i in range(6):mv('left',15,'leftthen'+str(i))
save(obs,'cycleprobeend')
print_state(obs['state'])
