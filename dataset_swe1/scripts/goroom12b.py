import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
 while o['state'].get('in_battle'):o,_,_=resolve_battle(env,o,verbose=False)
 return o
for i in range(15):
 obs,*_=step(env,{'right':True},15);obs=clean(obs)
 st=obs['state'];print('r',i,(st.get('px'),st.get('py'),st.get('room_name'),st.get('plot'),st.get('dialogue')),flush=True);save(obs,'r12go'+str(i))
 if st.get('room_name')!='room_ruins12A':break
print_state(obs['state'])
