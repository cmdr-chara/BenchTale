# Offline collision-grid solver for object-layout rooms, using UTMT room dumps.
import re,math,heapq
from collections import defaultdict
SIZES={
 'obj_solidexwide':(80,20),'obj_solidwide':(40,20),'obj_solidsmall':(20,20),
 'obj_solidthin':(20,20),'obj_solidlong':(20,20),'obj_solidtall':(20,20),
 'obj_solidextall_2':(20,80),
}
PLAYER=(20,30)
import os
PLAYER=(int(os.environ.get("PW","20")),int(os.environ.get("PH","30")))

def load_rooms(path='runs/tailrooms_dump.txt'):
 text=open(path).read()
 parts=re.split(r'^===== (room_water\S+) w(\d+) h(\d+) =====\n',text,flags=re.M)
 out={}
 for i in range(1,len(parts),4):
  name,w,h,body=parts[i],int(parts[i+1]),int(parts[i+2]),parts[i+3]
  objs=[]
  for mm in re.finditer(r'^(obj[^ ]+) @\((-?\d+),(-?\d+)\) scale\(([-\d.]+),([-\d.]+)\)',body,re.M):
   objs.append((mm.group(1),int(mm.group(2)),int(mm.group(3)),float(mm.group(4)),float(mm.group(5))))
  out[name]=(w,h,objs)
 return out

def solve(room,start,goal,step=5,margin=0):
 rooms=load_rooms();W,H,objs=rooms[room]
 rects=[]
 for typ,x,y,sx,sy in objs:
  if typ in SIZES:
   ww,hh=SIZES[typ]
   if typ=="obj_solidthin": rects.append((x+4,y,x+16,y+hh*sy,typ))
   else: rects.append((x,y,x+ww*sx,y+hh*sy,typ))
  elif typ=="obj_glowshroom":
   rects.append((x+1,y+10,x+19,y+20,typ))
 pw,ph=PLAYER
 # state coordinates are sprite top-left. Inflate obstacles by player extent.
 def blocked(px,py):
  if px<0 or py<0 or px+20>W or py+30>H:return True
  # margin optionally expands player for conservative clearance
  x1=px-margin;y1=py+19-margin;x2=px+pw+margin;y2=py+29+margin
  for a,b,c,d,t in rects:
   if x1<c and x2>a and y1<d and y2>b:return True
  return False
 def cell(v):return (int(round(v[0]/step)),int(round(v[1]/step)))
 sc,gc=cell(start),cell(goal)
 def ok(c):
  x,y=c[0]*step,c[1]*step
  return not blocked(x,y)
 def h(c):return abs(c[0]-gc[0])+abs(c[1]-gc[1])
 # goal is acceptable anywhere within 12px of target
 def done(c):return abs(c[0]*step-goal[0])<=10 and abs(c[1]*step-goal[1])<=12
 pq=[(h(sc),0,sc)];dist={sc:0};par={}
 dirs=[(1,0),(-1,0),(0,1),(0,-1)] if os.environ.get("ORTHO","1")=="1" else [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
 while pq:
  _,d,c=heapq.heappop(pq)
  if d!=dist.get(c):continue
  if done(c):
   path=[c]
   while c in par:c=par[c];path.append(c)
   path=path[::-1]
   return [(x*step,y*step) for x,y in path],rects
  cx,cy=c
  for dx,dy in dirs:
   n=(cx+dx,cy+dy)
   if not ok(n):continue
   # don't cut diagonal corners through blocked orthogonal cells
   if dx and dy and (not ok((cx+dx,cy)) or not ok((cx,cy+dy))):continue
   nd=d+(1.414 if dx and dy else 1)
   if nd<dist.get(n,999999):
    dist[n]=nd;par[n]=c;heapq.heappush(pq,(nd+h(n),nd,n))
 return None,rects

def simplify(path,eps=3):
 if not path:return []
 out=[path[0]]
 ld=None
 for a,b in zip(path,path[1:]):
  d=(0 if b[0]==a[0] else (1 if b[0]>a[0] else -1),0 if b[1]==a[1] else (1 if b[1]>a[1] else -1))
  if ld is not None and d!=ld:out.append(a)
  ld=d
 out.append(path[-1])
 # de-dupe
 res=[]
 for p in out:
  if not res or res[-1]!=p:res.append(p)
 return res

if __name__=='__main__':
 for margin in [0,1,2,3,4]:
  path,rects=solve('room_water16',(20,100),(585,240),margin=margin)
  print('margin',margin,'len',None if path is None else len(path),'end',None if path is None else path[-1])
  if path:
   print('simple',simplify(path)[:80])
   break
