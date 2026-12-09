import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import resolve_battle
env,obs=connect()
def clean(o):
 while o['state'].get('in_battle'):o,_,_=resolve_battle(env,o,verbose=False)
 return o
def mv(keys,h):
 global obs
 if isinstance(keys,str):keys={keys:True}
 obs,*_=step(env,keys,h);obs=clean(obs)
def go(tx,ty):
 for _ in range(100):
  st=obs['state'];x,y=st.get('px'),st.get('py')
  if abs(x-tx)<=3 and abs(y-ty)<=3:return
  keys={}
  if x<tx-3:keys['right']=True
  elif x>tx+3:keys['left']=True
  if y<ty-3:keys['down']=True
  elif y>ty+3:keys['up']=True
  mv(keys,4)
print('start',(obs['state']['px'],obs['state']['py']),flush=True)
go(110,150);print('near',(obs['state']['px'],obs['state']['py']),flush=True);save(obs,'save12_near')
# face downward toward save sparkle then interact; try a few nearby rows
for pos in [(110,150),(110,148),(110,152),(110,145)]:
 go(*pos)
 for k in range(3):
  mv('z',6);obs,*_=step(env,{},45);obs=clean(obs)
  st=obs['state'];print('z',pos,k,'dlg',st.get('dialogue'),'hp',st.get('hp'),'msg',repr(st.get('msg','')[:100]),flush=True)
  if st.get('dialogue'):break
 if obs['state'].get('dialogue'):break
# advance save dialogue and accept; usually z then left/right choice already save default
for i in range(8):
 mv('z',6);obs,*_=step(env,{},45);obs=clean(obs)
 st=obs['state'];print('adv',i,'dlg',st.get('dialogue'),'choice',st.get('choicer'),st.get('choice'),'hp',st.get('hp'),flush=True);save(obs,'saveadv'+str(i))
print_state(obs['state'])
