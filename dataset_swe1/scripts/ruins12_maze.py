import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
 while o['state'].get('in_battle'):o,_,_=resolve_battle(env,o,verbose=False)
 return o
def mv(keys,h,label=''):
 global obs
 if isinstance(keys,str):keys={keys:True}
 obs,*_=step(env,keys,h);obs=clean(obs);st=obs['state']
 if label:print(label,(st.get('px'),st.get('py'),st.get('room_name'),st.get('plot')),flush=True)
 return st
# phase 1: from west side of room12, exit left into 12B
for i in range(12):
 st=mv('left',15,'westout'+str(i))
 if st.get('room_name')!='room_ruins12':break
# phase 2: in 12B, drop to y128 if necessary and keep left until returning to room12 east side
for i in range(6):
 if obs['state'].get('room_name')!='room_ruins12B':break
 mv('down',6,'bdown'+str(i))
for i in range(15):
 if obs['state'].get('room_name')!='room_ruins12B':break
 st=mv('left',15,'bleft'+str(i))
# phase 3: now hopefully east side of room12. walk left toward x220, then north doorway.
for i in range(12):
 st=obs['state']
 if st.get('room_name')!='room_ruins12':break
 if (st.get('px') or 999)<=220:break
 mv('left',8,'eastalign'+str(i))
for i in range(8):
 st=obs['state']
 if st.get('room_name')!='room_ruins12':break
 mv('up',8,'north'+str(i))
save(obs,'ruins12_done')
print_state(obs['state'])
