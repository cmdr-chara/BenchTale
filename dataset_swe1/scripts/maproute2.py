from PIL import Image,ImageDraw
import numpy as np,cv2,heapq,time,math,pickle,re,sys,os
im=np.array(Image.open('runs/devin_swe1/room_water_undynebridge_map.png').convert('RGB'))
h,w=im.shape[:2]
r,g,b=[im[:,:,i].astype(int) for i in range(3)]
blue=((b>25)&(b>=r+15)&(b>=g+12) & ~((r<10)&(g<10)&(b>150))).astype(np.uint8)
# Fill the dark grid seams between plank boards, but do not close real void gaps.
blue=cv2.morphologyEx(blue,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
# Parse exact invisible collision rectangles exported from room data.
dims={'obj_solidextall_2':(20,80),'obj_solidexwide':(80,20),'obj_solidtall_2':(20,40),'obj_solidwide':(40,20),'obj_solidsmall':(20,20),'obj_solidlong':(20,20),'obj_solidlongleft':(20,20),'obj_solidtall':(20,20)}
solid=np.zeros((h,w),np.uint8)
inside=False
for line in open('tools/utmt/runs/ubridge_dump.txt'):
 if line.startswith('===== ROOM room_water_undynebridge '):inside=True;continue
 if line.startswith('===== ROOM ') and inside:break
 if not inside:continue
 m=re.match(r'(obj_solid\w+) @\(([-\d]+),([-\d]+)\)',line)
 if m:
  nm,x,y=m.group(1),int(m.group(2)),int(m.group(3))
  if nm in dims:
   ww,hh=dims[nm];x1=max(0,x);y1=max(0,y);x2=min(w,x+ww);y2=min(h,y+hh)
   if x2>x1 and y2>y1:solid[y1:y2,x1:x2]=1

def build(inflate=10,erode=0):
 m=blue.copy()
 sol=cv2.dilate(solid,np.ones((2*inflate+1,2*inflate+1),np.uint8)) if inflate else solid
 m[sol>0]=0
 if erode:m=cv2.erode(m,np.ones((2*erode+1,2*erode+1),np.uint8))
 return m

def nearest(mask,p,rad=60):
 x0,y0=p;best=None
 for y in range(max(0,y0-rad),min(h,y0+rad+1)):
  xs=np.nonzero(mask[y,max(0,x0-rad):min(w,x0+rad+1)])[0]
  for xx in xs:
   x=max(0,x0-rad)+int(xx);d=(x-x0)**2+(y-y0)**2
   if best is None or d<best[0]:best=(d,x,y)
 if best:return best[1],best[2]
 return None

def astar(mask,start,goal):
 sp=nearest(mask,start);gp=nearest(mask,goal)
 print('nearest',sp,gp,flush=True)
 if not sp or not gp:return None
 sx,sy=sp;gx,gy=gp
 def heur(x,y):
  dx=abs(x-gx);dy=abs(y-gy);return 10*(dx+dy)+(14-20)*min(dx,dy)
 N=w*h;garr=np.full(N,65535,np.uint16);par=np.full(N,-1,np.int32);closed=bytearray(N)
 si=sy*w+sx;gi=gy*w+gx;garr[si]=0;pq=[(heur(sx,sy),0,si)]
 dirs=[(1,0,10),(-1,0,10),(0,1,10),(0,-1,10),(1,1,14),(1,-1,14),(-1,1,14),(-1,-1,14)]
 pops=0;t=time.time()
 while pq:
  f,gg,cur=heapq.heappop(pq)
  if closed[cur]:continue
  closed[cur]=1;pops+=1
  if cur==gi:
   path=[];u=cur
   while u!=si and u>=0:path.append((u%w,u//w));u=int(par[u])
   path.append((sx,sy));path.reverse()
   print('found pops',pops,'time',time.time()-t,'cost',gg,'len',len(path),flush=True)
   return path
  x=cur%w;y=cur//w
  for dx,dy,cost in dirs:
   nx=x+dx;ny=y+dy
   if nx<0 or ny<0 or nx>=w or ny>=h or not mask[ny,nx]:continue
   if dx and dy and (not mask[y,nx] or not mask[ny,x]):continue
   ni=ny*w+nx
   if closed[ni]:continue
   ng=gg+cost
   if ng<garr[ni]:
    garr[ni]=ng;par[ni]=cur;heapq.heappush(pq,(ng+heur(nx,ny),ng,ni))
  if pops%300000==0:print('pops',pops,'time',time.time()-t,flush=True)
 print('not found pops',pops,flush=True);return None

def compress(path):
 if not path:return []
 out=[];lastsig=None
 for i in range(1,len(path)):
  dx=path[i][0]-path[i-1][0];dy=path[i][1]-path[i-1][1]
  sig=(0 if dx==0 else int(math.copysign(1,dx)),0 if dy==0 else int(math.copysign(1,dy)))
  if lastsig is None:lastsig=sig;st=i-1
  elif sig!=lastsig:
   out.append((path[st],path[i-1],lastsig));st=i-1;lastsig=sig
 if lastsig:out.append((path[st],path[-1],lastsig))
 return out

if __name__=='__main__':
 inflate=int(sys.argv[1]) if len(sys.argv)>1 else 10
 erode=int(sys.argv[2]) if len(sys.argv)>2 else 0
 mask=build(inflate,erode)
 print('mask pixels',int(mask.sum()),'inflate',inflate,'erode',erode,flush=True)
 path=astar(mask,(35,95),(1900,1020))
 if path:
  suf=f'_i{inflate}_e{erode}'
  pickle.dump(path,open('runs/devin_swe1/path2'+suf+'.pkl','wb'))
  print('segments:')
  for p,q,d in compress(path):print(p,'->',q,d)
  out=Image.open('runs/devin_swe1/room_water_undynebridge_map.png').convert('RGB')
  dr=ImageDraw.Draw(out);dr.line(path,fill=(255,255,0),width=3)
  for p in path[::100]:dr.ellipse((p[0]-3,p[1]-3,p[0]+3,p[1]+3),fill=(255,0,0))
  out.save('runs/devin_swe1/route2'+suf+'.png')
