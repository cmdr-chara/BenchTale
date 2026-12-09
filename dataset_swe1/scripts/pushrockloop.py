import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from scanrock import axis_to
from battlectl import resolve_battle
from PIL import Image
import numpy as np

def largest_comp(a,color,yr=(620,850),xr=(100,1500)):
 x0,x1=xr;y0,y1=yr
 mask=np.all(a[y0:y1,x0:x1]==color,axis=2)
 H,W=mask.shape;seen=np.zeros_like(mask,bool);best=None
 for yy,xx in zip(*np.where(mask)):
  if seen[yy,xx]:continue
  st=[(yy,xx)];seen[yy,xx]=1;xs=[];ys=[]
  while st:
   cy,cx=st.pop();xs.append(cx+x0);ys.append(cy+y0)
   for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
    ny,nx=cy+dy,cx+dx
    if 0<=ny<H and 0<=nx<W and mask[ny,nx] and not seen[ny,nx]:seen[ny,nx]=1;st.append((ny,nx))
  n=len(xs)
  if n>100:
   v=(n,min(xs),max(xs),min(ys),max(ys),sum(xs)/n,sum(ys)/n)
   if best is None or n>best[0]:best=v
 return best

def measure(path):
 a=np.array(Image.open(path).convert('RGB'))
 r=largest_comp(a,(192,192,192)); p=largest_comp(a,(200,194,226))
 if not r or not p:return None
 return {'gap':p[1]-r[2],'centerdiff':p[5]-r[5],'rock':r,'plate':p}

def run():
 env,obs=connect()
 for cycle in range(5):
  obs,ok=axis_to(env,tx=125,ty=157,limit=35)
  obs,ok=axis_to(env,tx=125,ty=148,limit=35)
  print('cycle',cycle,'start',obs['state'].get('px'),obs['state'].get('py'),flush=True)
  for j in range(6):
   obs,*_=move(env,'right',hold=10)
   st=obs['state']
   if st.get('in_battle'):
    obs,okb,t=resolve_battle(env,obs,verbose=False)
   if st.get('dialogue'):
    print('dialogue!',repr(clean_msg(st.get('msg','')).split('|||')[0]));break
  path=save(obs,f'rockcycle_{cycle}')
  m=measure(path); print('measure',cycle,m and (m['gap'],m['centerdiff']),'pos',obs['state'].get('px'),obs['state'].get('py'),flush=True)
  if m and m['centerdiff']<60:
   print('rock close enough');break
 print_state(obs['state'])
if __name__=='__main__':run()
