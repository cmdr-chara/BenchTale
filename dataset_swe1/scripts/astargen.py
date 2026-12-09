import re,heapq,math,sys
room=sys.argv[1];start=tuple(map(int,sys.argv[2].split(',')));goal=tuple(map(int,sys.argv[3].split(',')))
lines=open('tools/utmt/runs/waterfall_reverse_rooms.txt').read().splitlines();on=False;walls=[];W=640;H=480
for l in lines:
 if l.startswith('ROOM '+room):
  on=True;m=re.search(r'w=(\d+) h=(\d+)',l);W,H=map(int,m.groups());continue
 if l.startswith('ROOM ') and on:break
 if on and l.startswith(' ') and ('solid' in l or 'obj_sul' in l or 'obj_sur' in l or 'obj_sdl' in l or 'obj_sdr' in l):
  m=re.search(r'x=(-?\d+) y=(-?\d+) sx=([\d.]+) sy=([\d.]+) spr=\S+ sw=(\d+) sh=(\d+)',l)
  if m:
   x,y,sxx,syy,sw,sh=m.groups();x=int(x);y=int(y);sw=int(sw)*float(sxx);sh=int(sh)*float(syy)
   walls.append((x,y,x+sw-1,y+sh-1))
def collxy(x,y):
 x1,y1,x2,y2=x,y+19,x+19,y+29
 if x<0 or x+19>=W or y+19<0 or y+29>=H:return True
 for a,b,c,d in walls:
  if x1<c and x2>a and y1<d and y2>b:return True
 return False
sk=(round(start[0]/3),round(start[1]/3))
openh=[(0,sk)];prev={sk:None};gs={sk:0};end=None;cnt=0
while openh and cnt<400000:
 _,k=heapq.heappop(openh);cnt+=1;x,y=k[0]*3,k[1]*3
 if abs(x-goal[0])<=6 and abs(y-goal[1])<=6:end=k;break
 for dx,dy in [(3,0),(-3,0),(0,3),(0,-3),(3,3),(3,-3),(-3,3),(-3,-3)]:
  nx,ny=x+dx,y+dy;nk=(round(nx/3),round(ny/3))
  if nk in gs or collxy(nx,ny):continue
  ng=gs[k]+math.hypot(dx,dy);h=math.hypot(nx-goal[0],ny-goal[1])
  gs[nk]=ng;prev[nk]=k;heapq.heappush(openh,(ng+h,nk))
print('cnt',cnt,'end',end,'walls',len(walls),'WH',W,H)
if end:
 path=[];k=end
 while k is not None:path.append((k[0]*3,k[1]*3));k=prev[k]
 path=path[::-1]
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
 print('waypoints',out)
 open(f'runs/devin_swe1/{room}_path.txt','w').write(repr(out))
