import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
 while o['state'].get('in_battle'): o,_,_=resolve_battle(env,o,verbose=False)
 return o
def mv(keys,h,label=None):
 global obs
 if isinstance(keys,str):keys={keys:True}
 obs,*_=step(env,keys,h);obs=clean(obs)
 if label:
  st=obs['state'];print(label,(st.get('px'),st.get('py'),st.get('room_name')),flush=True);save(obs,label)
def tapseq(k,n,label):
 for i in range(n):mv(k,4,label+str(i))
# mimic the successful serpentine route
print('start',(obs['state']['px'],obs['state']['py'],obs['state']['room_name']),flush=True)
# lower lane then east under bottom rock
tapseq('down',3,'exd')
for i in range(8):
 mv('right',12,'exr'+str(i))
 if (obs['state'].get('px') or 0)>=360:break
# climb beside barrier/column, then weave east around water edges
tapseq('up',5,'exu')
for i in range(5):mv('right',12,'exr2_'+str(i))
tapseq('up',4,'exu2_')
for i in range(3):mv('right',12,'exr3_'+str(i))
tapseq('down',3,'exd2_')
for i in range(6):
 mv('right',15,'exfinal'+str(i))
 if obs['state'].get('room_name')!='room_ruins11':break
print_state(obs['state'])
