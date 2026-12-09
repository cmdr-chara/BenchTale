import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
 while o['state'].get('in_battle'): o,_,_=resolve_battle(env,o,verbose=False)
 return o
obs=clean(obs)
def st():return obs['state']
def pos():return (st().get('px'),st().get('py'),st().get('dialogue'),st().get('interact'))
def mv(keys,h,label=None):
 global obs
 if isinstance(keys,str):keys={keys:True}
 obs,*_=step(env,keys,h);obs=clean(obs)
 if label:save(obs,label);print(label,pos(),flush=True)
def go(tx,ty):
 for _ in range(120):
  x,y=st().get('px'),st().get('py')
  if abs(x-tx)<=2 and abs(y-ty)<=2:return
  keys={}
  if x<tx-2:keys['right']=True
  elif x>tx+2:keys['left']=True
  if y<ty-2:keys['down']=True
  elif y>ty+2:keys['up']=True
  if not keys:break
  mv(keys,4)
 print('goend',pos(),flush=True)
print('start',pos(),flush=True)
# dismiss dialogue if any
for _ in range(3):
 if not st().get('dialogue'):break
 mv({},50);mv('z',5)
# return near the bottom rock's interaction spot
go(200,156);save(obs,'coax_start')
for cyc in range(4):
 print('cycle',cyc,'pre',pos(),flush=True)
 mv('z',6,'cz'+str(cyc)+'_open')
 mv({},60,'cz'+str(cyc)+'_type')
 mv('z',6,'cz'+str(cyc)+'_next')
 mv({},60,'cz'+str(cyc)+'_type2')
 mv('z',6,'cz'+str(cyc)+'_close')
 mv({},90,'cz'+str(cyc)+'_after')
 print('cycle',cyc,'post',pos(),flush=True)
print_state(st())
