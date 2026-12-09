from PIL import Image,ImageDraw
import numpy as np,cv2,re
im=np.array(Image.open('runs/devin_swe1/room_water_undynebridge_map.png').convert('RGB'))
h,w=im.shape[:2]
r,g,b=[im[:,:,i].astype(int) for i in range(3)]
# broad blue/purple plank pixels; excludes pure black, includes shadowed plank edges.
blue=(b>25)&(b>=r+15)&(b>=g+12)
# remove pure annotation blue unless it is adjacent to real dark plank? Simple: very bright pure blue is annotation.
blue &= ~((r<10)&(g<10)&(b>150))
# parse solid instances from ubridge dump
solid=np.zeros((h,w),np.uint8)
dims={'obj_solidextall_2':(20,80),'obj_solidexwide':(80,20),'obj_solidtall_2':(20,40),'obj_solidwide':(40,20),'obj_solidsmall':(20,20),'obj_solidlong':(20,20),'obj_solidlongleft':(20,20),'obj_solidtall':(20,20)}
txt=open('tools/utmt/runs/ubridge_dump.txt').read().splitlines()
inside=False;count=0
for line in txt:
 if line.startswith('===== ROOM room_water_undynebridge '):inside=True;continue
 if line.startswith('===== ROOM ') and inside:break
 if not inside:continue
 m=re.match(r'(obj_solid\w+) @\(([-\d]+),([-\d]+)\)',line)
 if m:
  nm,x,y=m.group(1),int(m.group(2)),int(m.group(3))
  if nm in dims:
   ww,hh=dims[nm];x1=max(0,x);y1=max(0,y);x2=min(w,x+ww);y2=min(h,y+hh)
   if x2>x1 and y2>y1:solid[y1:y2,x1:x2]=1;count+=1
print('solids',count)
# variants
for name,base in [('orig',np.zeros((h,w),np.uint8)),('blue',blue.astype(np.uint8))]:
 if name=='orig':
  cols=[(20,26,73),(17,11,49),(5,6,33),(13,8,101)]
  for c in cols:base|=np.all(im==c,axis=2).astype(np.uint8)
 for er in [0,3,5,8]:
  for sub in [0,5,10]:
   m=base.copy()
   if sub:
    sol=cv2.dilate(solid,np.ones((2*sub+1,2*sub+1),np.uint8))
    m[sol>0]=0
   if er:
    m=cv2.erode(m,np.ones((2*er+1,2*er+1),np.uint8))
   # close only tiny 1px holes, not big gaps
   #m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
   scale=2
   vis=np.zeros((h,w,3),np.uint8)
   vis[:,:,0]=im[:,:,0]//3;vis[:,:,1]=im[:,:,1]//3;vis[:,:,2]=im[:,:,2]//3
   vis[m>0]=[255,255,255]
   crop=Image.fromarray(vis).crop((680,80,830,240)).resize((300,320),Image.NEAREST)
   crop.save(f'runs/devin_swe1/mask_{name}_e{er}_s{sub}.png')
   print(name,er,sub,'pixels',int(m.sum()),'at x743y161',m[161,743],'x770y161',m[161,770])
