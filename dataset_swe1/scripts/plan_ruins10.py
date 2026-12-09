import numpy as np
from collections import deque
from pathlib import Path
W,H=580,760
step=2
gw,gh=W//step,H//step
# foot-center domain positions: player x+10,y+25. Allow x player 0..W-20, y 0..H-30 roughly.
occ=np.zeros((gh,gw),dtype=bool)
def dilate_rect(x0,y0,x1,y1,rx=10,ry=5):
    # forbidden foot-center coordinates expanded by half bbox
    x0=max(0,int(np.floor((x0-rx)/step))); x1=min(gw-1,int(np.ceil((x1+rx)/step)))
    y0=max(0,int(np.floor((y0-ry)/step))); y1=min(gh-1,int(np.ceil((y1+ry)/step)))
    if x1>=x0 and y1>=y0:occ[y0:y1+1,x0:x1+1]=1
def rect(x,y,w,h):dilate_rect(x,y,x+w,y+h)
# solid definitions from room dump; solidlong xscale400, solidtall yscale400
for x,y in [(240,300),(540,200),(360,160),(0,80)]:rect(x,y,min(8000,W-x),20)
for x,y in [(540,520)]:rect(x,y,20,min(8000,H-y))
for x,y in [(360,100),(540,260),(220,220),(220,260),(220,620),(220,660),(360,500),(360,540),(220,580),(20,520),(20,480),(220,540),(220,160)]:rect(x,y,20,40)
for x,y in [(360,140),(220,200),(70,140),(560,260)]:rect(x,y,20,20)
for x,y in [(100,140),(150,140),(200,140),(20,140),(30,540),(80,540),(130,540),(180,540),(390,560),(440,560),(490,560)]:rect(x,y,40,20)
for x,y in [(220,700),(40,480)]:rect(x,y,min(8000,W-x),20) # solidlong instances lower
# holes: precise bitmaps, expanded approx by foot half extents using shift union in world then grid
lines=Path('runs/holemask.txt').read_text().splitlines()[:160]
hole=np.zeros((H,W),dtype=bool)
for ox,oy in [(238,138),(160,272)]:
 for yy,line in enumerate(lines):
  if yy+oy>=H:break
  xs=np.frombuffer(line.encode(),dtype=np.uint8)==ord('1')
  if xs.any():
   end=min(W,ox+len(xs)); hole[oy+yy,ox:end]=xs[:end-ox]
# dilate hole by foot radius 10x5 using shifts
hd=np.zeros_like(hole)
for dy in range(-5,6):
 for dx in range(-10,11):
  ys=slice(max(0,dy),min(H,H+dy)); yt=slice(max(0,-dy),min(H,H-dy))
  xs=slice(max(0,dx),min(W,W+dx)); xt=slice(max(0,-dx),min(W,W-dx))
  hd[yt,xt] |= hole[ys,xs]
# resample blocking if either pixel in step cell blocked (use reshape max)
hh=hd[:gh*step,:gw*step].reshape(gh,step,gw,step).max(axis=(1,3))
occ |= hh
# boundaries as foot center valid range; xcenter 10..W-10,y center25..H-5
valid=np.ones_like(occ)
valid[:int(25/step),:]=0
valid[:,:int(10/step)]=0
valid[:,int((W-10)/step)+1:]=0
occ |= ~valid

def bfs(start,goal):
 sx,sy=start;gx,gy=goal
 sx//=step;sy//=step;gx//=step;gy//=step
 # find nearest free around start/goal
 def freecell(c):
  x,y=c
  if 0<=x<gw and 0<=y<gh and not occ[y,x]:return c
  best=None
  for r in range(1,15):
   for yy in range(y-r,y+r+1):
    for xx in range(x-r,x+r+1):
     if 0<=xx<gw and 0<=yy<gh and not occ[yy,xx]:return (xx,yy)
  return None
 a=freecell((sx,sy));b=freecell((gx,gy))
 print('cells',a,b,'occ',occ[a[1],a[0]] if a else None,occ[b[1],b[0]] if b else None)
 q=deque([a]);prev={a:None}
 while q:
  c=q.popleft()
  if c==b:break
  x,y=c
  for nb in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
   xx,yy=nb
   if 0<=xx<gw and 0<=yy<gh and not occ[yy,xx] and nb not in prev:
    prev[nb]=c;q.append(nb)
 if b not in prev:
  print('no path; reached',len(prev));return []
 path=[];c=b
 while c is not None:path.append(c);c=prev[c]
 path=path[::-1]
 return [(x*step,y*step) for x,y in path]

def compress(path):
 if not path:return []
 out=[path[0]]
 i=0
 while i<len(path)-1:
  j=len(path)-1
  # greedy furthest straight line sample clear
  def clear(p,q):
   x0,y0=p;x1,y1=q;n=max(abs(x1-x0),abs(y1-y0))//step+1
   for k in range(n+1):
    x=round(x0+(x1-x0)*k/max(1,n));y=round(y0+(y1-y0)*k/max(1,n))
    if occ[min(gh-1,y//step),min(gw-1,x//step)]:return False
   return True
  while j>i+1 and not clear(path[i],path[j]):j-=1
  out.append(path[j]);i=j
 return out
if __name__=='__main__':
 # use foot centers: start player 528,220 -> 538,245 ; goal player 20,110 -> 30,135
 p=bfs((538,245),(30,135))
 print('path len',len(p),'firstlast',p[:3],p[-3:])
 cp=compress(p)
 print('compressed',len(cp),cp)
 # coarse ascii every 10 grid cells, upper 420
 small=occ[:220:5,::5]
 chars=np.where(small,'#','.')
 print('\n'.join(''.join(r) for r in chars[:45]))
