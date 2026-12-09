from PIL import Image,ImageDraw
import numpy as np,cv2,heapq,time,math,pickle
im=np.array(Image.open('runs/devin_swe1/room_water_undynebridge_map.png').convert('RGB'))
cols=[(20,26,73),(17,11,49),(5,6,33),(13,8,101)]
base=np.zeros(im.shape[:2],np.uint8)
for c in cols:base|=np.all(im==c,axis=2).astype(np.uint8)
mask=cv2.morphologyEx(base,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
h,w=mask.shape

def nearest(p,rad=30):
 x0,y0=p;best=None
 for y in range(max(0,y0-rad),min(h,y0+rad+1)):
  for x in range(max(0,x0-rad),min(w,x0+rad+1)):
   if mask[y,x]:
    d=(x-x0)**2+(y-y0)**2
    if best is None or d<best[0]:best=(d,x,y)
 return best[1:]

def astar(start,goal):
 sx,sy=nearest(start);gx,gy=nearest(goal)
 print('nearest start',sx,sy,'goal',gx,gy,flush=True)
 def heur(x,y):
  dx=abs(x-gx);dy=abs(y-gy);return 10*(dx+dy)+(14-20)*min(dx,dy)
 # arrays indexed y*w+x; g in cost units
 N=w*h
 g=np.full(N,65535,dtype=np.uint16)  # max path ~30k costs fits
 par=np.full(N,-1,dtype=np.int32)
 closed=bytearray(N)
 si=sy*w+sx;gi=gy*w+gx;g[si]=0
 pq=[(heur(sx,sy),0,si)]
 dirs=[(1,0,10),(-1,0,10),(0,1,10),(0,-1,10),(1,1,14),(1,-1,14),(-1,1,14),(-1,-1,14)]
 t=time.time();pops=0
 while pq:
  f,gg,cur=heapq.heappop(pq)
  if closed[cur]:continue
  closed[cur]=1;pops+=1
  if cur==gi:
   print('found pops',pops,'time',time.time()-t,'cost',gg,flush=True)
   path=[];u=cur
   while u!=si and u>=0:
    path.append((u%w,u//w));u=int(par[u])
   path.append((sx,sy));path.reverse()
   return path
  x=cur%w;y=cur//w
  for dx,dy,cost in dirs:
   nx=x+dx;ny=y+dy
   if nx<0 or ny<0 or nx>=w or ny>=h:continue
   if not mask[ny,nx]:continue
   # no corner cutting through blocked orthogonal neighbors
   if dx and dy and (not mask[y,nx] or not mask[ny,x]):continue
   ni=ny*w+nx
   if closed[ni]:continue
   ng=gg+cost
   if ng<g[ni]:
    g[ni]=ng;par[ni]=cur
    heapq.heappush(pq,(ng+heur(nx,ny),ng,ni))
  if pops%200000==0:print('pops',pops,'time',time.time()-t,flush=True)
 print('not found')
 return None

if __name__=='__main__':
 path=astar((40,100),(1900,1020))
 if path:
  pickle.dump(path,open('runs/devin_swe1/path.pkl','wb'))
  print('len',len(path),'first',path[:10],'last',path[-10:])
  out=Image.open('runs/devin_swe1/room_water_undynebridge_map.png').convert('RGB')
  dr=ImageDraw.Draw(out)
  dr.line(path,fill=(255,255,0),width=3)
  for p in path[::100]:dr.ellipse((p[0]-3,p[1]-3,p[0]+3,p[1]+3),fill=(255,0,0))
  out.save('runs/devin_swe1/route_overlay.png')
