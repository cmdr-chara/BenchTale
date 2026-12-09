import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
 while o['state'].get('in_battle'): o,_,_=resolve_battle(env,o,verbose=False)
 return o
obs=clean(obs)
def mv(keys,h,label=None):
 global obs
 if isinstance(keys,str):keys={keys:True}
 obs,*_=step(env,keys,h);obs=clean(obs)
 if label:
  save(obs,label);st=obs['state'];print(label,(st.get('px'),st.get('py')),flush=True)
def gy(ty):
 for _ in range(30):
  y=obs['state']['py']
  if abs(y-ty)<=1:return
  mv('down' if y<ty else 'up',3)
def gx(tx):
 for _ in range(80):
  x=obs['state']['px']
  if abs(x-tx)<=2:return
  mv('right' if x<tx else 'left',3)
# test rows one at a time, always retreat left first using open lower area
for ty in [168,171,174,177,180,183]:
 # retreat to x170 at current row/open space, then align
 gx(170);gy(ty);save(obs,'rowpre'+str(ty))
 for j in range(5):mv('right',12,'row'+str(ty)+'_'+str(j))
 print('rowdone',ty,(obs['state']['px'],obs['state']['py']),flush=True)
print_state(obs['state'])
