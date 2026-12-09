import re,heapq,math,sys
lines=open('tools/utmt/runs/waterfall_reverse_rooms.txt').read().splitlines();on=False;walls=[]
for l in lines:
 if l.startswith('ROOM room_water17'):on=True;continue
 if l.startswith('ROOM ') and on:break
 if on and l.startswith(' '):
  m=re.search(r'(obj_solidthin|obj_solidsmall|obj_solidwide|obj_solidexwide) x=(-?\d+) y=(-?\d+)',l)
  if m:
   typ,x,y=m.groups();x=int(x);y=int(y)
   if typ=='obj_solidthin': r=(x+4,y,x+15,y+19)
   elif typ=='obj_solidsmall': r=(x,y,x+19,y+19)
   elif typ=='obj_solidwide': r=(x,y,x+39,y+19)
   else: r=(x,y,x+79,y+19)
   walls.append(r)
# collision: player bbox x..x+19, y+19..y+29
def collxy(x,y):
 x1,y1,x2,y2=x,y+19,x+19,y+29
 if x<0 or x+19>=640 or y+19<0 or y+29>=540:return True
 for a,b,c,d in walls:
  if x1<=c and x2>=a and y1<=d and y2>=b:return True
 return False
# bit grid at step3 lattice anchored 0
def astar(start,goal):
 def kk(p):return (round(p[0]/3),round(p[1]/3))
 sk,gl=kk(start),kk(goal)
 openh=[(0,sk)];prev={sk:None};gs={sk:0};end=None;cnt=0
 while openh and cnt<200000:
  _,k=heapq.heappop(openh);cnt+=1
  x,y=k[0]*3,k[1]*3
  if abs(x-goal[0])<=5 and abs(y-goal[1])<=5:end=k;break
  for dx,dy in [(3,0),(-3,0),(0,3),(0,-3),(3,3),(3,-3),(-3,3),(-3,-3)]:
   nx,ny=x+dx,y+dy;nk=(nx//3,ny//3)
   if nk in gs or collxy(nx,ny):continue
   ng=gs[k]+math.hypot(dx,dy);h=math.hypot(nx-goal[0],ny-goal[1])
   gs[nk]=ng;prev[nk]=k;heapq.heappush(openh,(ng+h,nk))
 print('cnt',cnt,'end',end)
 if not end:return []
 path=[];k=end
 while k is not None:path.append((k[0]*3,k[1]*3));k=prev[k]
 path=path[::-1]
 # line-of-sight compression sampling every px step along straight lines
 def free_line(a,b):
  steps=max(abs(b[0]-a[0]),abs(b[1]-a[1]),1)
  for i in range(steps+1):
   t=i/steps;x=round(a[0]+(b[0]-a[0])*t);y=round(a[1]+(b[1]-a[1])*t)
   if collxy(x,y):return False
  return True
 out=[path[0]];i=0
 while i<len(path)-1:
  j=len(path)-1
  while j>i+1 and not free_line(path[i],path[j]):j-=1
  out.append(path[j]);i=j
 return out
if __name__=='__main__':
 start=(277,68);goal=(20,95)
 out=astar(start,goal)
 print('waypoints',out)
 open('runs/devin_swe1/w17_exact_path.txt','w').write(repr(out))
