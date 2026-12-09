import numpy as np
from collections import deque
from pathlib import Path
W,H=580,760
# occupancy indexed by player top-left x,y. valid x 0..W-20, y 0..H-30
ow,oh=W-19,H-29
occ=np.zeros((oh,ow),dtype=bool)
def block_rect(rx,ry,rw,rh):
    # exact bbox intersection: player x..x+19, y+19..y+29
    x0=max(0,rx-19); x1=min(ow-1,rx+rw-1)
    y0=max(0,ry-29); y1=min(oh-1,ry+rh-20)
    if x1>=x0 and y1>=y0:occ[y0:y1+1,x0:x1+1]=1
# structural solid objects (positive huge scales clipped to room)
for x,y in [(240,300),(540,200),(360,160),(0,80),(220,700),(40,480)]:block_rect(x,y,min(8000,W-x),20)
for x,y in [(540,520)]:block_rect(x,y,20,min(8000,H-y))
for x,y in [(360,100),(540,260),(220,220),(220,260),(220,620),(220,660),(360,500),(360,540),(220,580),(20,520),(20,480),(220,540),(220,160)]:block_rect(x,y,20,40)
for x,y in [(360,140),(220,200),(70,140),(560,260)]:block_rect(x,y,20,20)
for x,y in [(100,140),(150,140),(200,140),(20,140),(30,540),(80,540),(130,540),(180,540),(390,560),(440,560),(490,560)]:block_rect(x,y,40,20)
# holes exact bitmap: mark forbidden player positions for each opaque hole pixel
from PIL import Image
im=Image.open('tools/utmt/runs/holemask_real.png').convert('RGBA')
# exported image is cropped to sprite collision margins (10,8)-(300,159); opaque black pixels are the hole mask
for ox,oy in [(238,138),(160,272)]:
 for yy in range(im.height):
  for xx in range(im.width):
   if im.getpixel((xx,yy))[3]>0:block_rect(ox+10+xx,oy+8+yy,1,1)
# outer bounds already implicit

def nearestfree(c):
 x,y=map(int,c)
 if 0<=x<ow and 0<=y<oh and not occ[y,x]:return (x,y)
 for r in range(1,20):
  for yy in range(max(0,y-r),min(oh,y+r+1)):
   for xx in range(max(0,x-r),min(ow,x+r+1)):
    if not occ[yy,xx]:return (xx,yy)
 return None

def bfs(start,goal):
 a=nearestfree(start);b=nearestfree(goal)
 print('startgoal',a,b,'occ?',occ[a[1],a[0]] if a else None,occ[b[1],b[0]] if b else None)
 if not a or not b:return []
 q=deque([a]);prev=np.full((oh,ow,2),-1,dtype=np.int16);seen=np.zeros((oh,ow),dtype=bool);seen[a[1],a[0]]=1
 while q:
  x,y=q.popleft()
  if (x,y)==b:break
  for xx,yy in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
   if 0<=xx<ow and 0<=yy<oh and not seen[yy,xx] and not occ[yy,xx]:
    seen[yy,xx]=1;prev[yy,xx]=[x,y];q.append((xx,yy))
 print('reached',seen.sum(),'found',seen[b[1],b[0]])
 if not seen[b[1],b[0]]:return []
 path=[];c=b
 while c!=a:
  path.append(c);x,y=c;c=tuple(int(v) for v in prev[y,x])
 path.append(a);path.reverse()
 return path

def compress(path):
 if not path:return []
 # simplify collinear and keep spacing <=8 for follower
 out=[path[0]]
 last=np.array(path[0]);d0=None
 for p in path[1:]:
  d=np.sign(np.array(p)-last)
  if d0 is not None and tuple(d)!=tuple(d0):out.append(tuple(last))
  d0=tuple(d);last=np.array(p)
 out.append(path[-1])
 # densify long segments every 15px
 dense=[]
 for a,b in zip(out,out[1:]):
  dense.append(a)
  ax,ay=a;bx,by=b;n=max(abs(bx-ax),abs(by-ay))//15
  for i in range(1,n+1):dense.append((round(ax+(bx-ax)*i/(n+1)),round(ay+(by-ay)*i/(n+1))))
 dense.append(out[-1])
 return dense
if __name__=='__main__':
 for st,gl,name in [((20,100),(528,220),'WtoE'),((528,220),(20,100),'EtoW')]:
  path=bfs(st,gl);cp=compress(path)
  print(name,'pathlen',len(path),'compressed',len(cp),cp[:80])
  if cp:
   import pickle;pickle.dump(cp,open('runs/devin_swe1/ruins10_'+name+'.pkl','wb'))
