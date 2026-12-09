import sys,time,os,json,math,shutil
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav,rg_control
from undertale_bench.ipc import _os_key
from undertale_bench.window import find_window,grab
import numpy as np,cv2

def log(*a):print(*a,flush=True)
def red_components(img):
 x0,y0,x1,y1=275,55,371,386
 cr=img[y0:y1,x0:x1]
 R,G,B=cr[:,:,0],cr[:,:,1],cr[:,:,2]
 m=((R>190)&(G<90)&(B<90)).astype('uint8')
 n,l,st,ce=cv2.connectedComponentsWithStats(m,8)
 out=[]
 for i in range(1,n):
  x,y,w,h,a=st[i]
  if 5<=a<=150 and w<=25 and h<=25:
   out.append((float(ce[i][0]+x0),float(ce[i][1]+y0),int(a),(int(x+x0),int(y+y0),int(w),int(h))))
 return out

def catch_debug(maxt=16,dirname='runs/devin_swe1/catchframes'):
 log('catch_debug start')
 if os.path.exists(dirname):shutil.rmtree(dirname)
 os.makedirs(dirname,exist_ok=True)
 w=find_window();held=set();gt=rg_control.Tracker();wt=rg_control.Tracker()
 t0=time.time();lastt=t0;lastact=(0,0);frames=[];meta=[];lastsave=0;offx=0.0;offy=0.0;offn=0
 try:
  while time.time()-t0<maxt:
   now=time.time();dt=min(.12,max(.015,now-lastt));lastt=now
   st=drv.st()
   if not st.get('in_battle'):return False,'endbattle'
   hp=st.get('hp') or 0
   if hp<=0:return False,'dead'
   sx,sy=st.get('soul_x'),st.get('soul_y')
   if sx is None or sy is None:time.sleep(.02);continue
   if sy>=420:
    log('menu/end hp',hp);return True,'menu'
   img=grab(w[1])
   greens,whites=rg_control.detect(img)
   reds=red_components(img)
   # calibrate visual offset using red heart when visible
   red=None
   if reds:
    red=max(reds,key=lambda q:q[2])
    ox=red[0]-sx;oy=red[1]-sy
    if abs(ox)<20 and abs(oy)<20:
     offx=(offx*offn+ox)/(offn+1);offy=(offy*offn+oy)/(offn+1);offn+=1
   vsx=sx+offx;vsy=sy+offy
   gtracks=gt.update(greens,dt);wtracks=wt.update(whites,dt)
   target=None
   if gtracks:
    # prefer large dense components; ignore tiny entering fragments until usable
    cand=[q for q in gtracks if q['area']>=180]
    if cand:
     g=max(cand,key=lambda q:q['area'])
     vx=max(-150,min(150,g.get('vx',0)));vy=max(-130,min(130,g.get('vy',0)))
     target=(g['x'],g['y'],vx,vy,g['area'],g.get('bbox'))
   speed=95.0;steps=7;dtp=.075
   acts=[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,-1),(-1,1),(1,1),(0,0)]
   best=None
   for a in acts:
    px,py=vsx,vsy;cost=0.0;endg=999.0;mindg=999.0
    for stp in range(1,steps+1):
     tt=stp*dtp
     px=max(282,min(363,px+a[0]*speed*dtp))
     py=max(62,min(378,py+a[1]*speed*dtp))
     # white stars: avoid imminent collisions, but do not let distant stars dominate interception
     for b in wtracks:
      bx=b['x']+b.get('vx',0)*tt*.85;by=b['y']+b.get('vy',0)*tt*.85
      dn=math.hypot((px-bx)/13.5,(py-by)/13.5)
      if dn<1.0:cost+=105/(dn+.12)
      elif dn<1.8:cost+=5/(dn+.08)
     if target:
      gx=target[0]+target[2]*tt;gy=target[1]+target[3]*tt
      dg=math.hypot(px-gx,py-gy)
      mindg=min(mindg,dg);endg=dg
      cost+=0.045*dg
     cost+=0.002*abs(px-321)
    if target:
     cost+=0.10*endg
     if mindg<7:cost-=60
     elif mindg<13:cost-=28
     elif mindg<20:cost-=8
    else:
     cost+=0.025*math.hypot(px-321,py-230)
    if a!=lastact:cost+=0.22
    if best is None or cost<best[0]:best=(cost,a)
   act=best[1];lastact=act
   keys=[]
   if act[0]<0:keys.append('left')
   elif act[0]>0:keys.append('right')
   if act[1]<0:keys.append('up')
   elif act[1]>0:keys.append('down')
   rg_control.setkeys(keys,held)
   overlap=False;gd=None;gb=None
   if target:
    gd=math.hypot(vsx-target[0],vsy-target[1])
    gb=target[5]
    if red and gb:
     rx,ry,rw,rh=red[3];x,y,tw,th=gb
     overlap=not (rx+rw<x or x+tw<rx or ry+rh<y or y+th<ry)
   rec={'t':round(now-t0,2),'hp':hp,'state':[sx,sy],'vis':[round(vsx,1),round(vsy,1)],'off':[round(offx,1),round(offy,1)],'act':act,'gd':None if gd is None else round(gd,1),'ov':overlap,'g':None if not target else [round(target[0],1),round(target[1],1),round(target[2],1),round(target[3],1),int(target[4]),target[5]],'red':None if not red else [round(red[0],1),round(red[1],1),red[2],red[3]],'nw':len(wtracks)}
   meta.append(rec)
   if now-lastsave>.24:
    frames.append((len(frames),img.copy(),rec));lastsave=now
   time.sleep(.015)
 finally:
  rg_control.release()
  for i,img,rec in frames:
   cv2.imwrite(os.path.join(dirname,'f%03d.png'%i),img[:,:,::-1])
  open(os.path.join(dirname,'meta.json'),'w').write(json.dumps({'frames':[r for _,_,r in frames],'all':meta},indent=2))
  log('saved frames',len(frames),'meta',len(meta))
 return True,'timeout'

def main():
 hotnav.attach();rg_control.release()
 st=drv.st();log('pre',{k:st.get(k) for k in ['soul_x','soul_y','hp','myfight','in_battle']})
 # assumes main battle menu; clean armor RG02
 ok=rg_control.choose_act_target_act('rg02','clean')
 log('choose clean',ok,{k:drv.st().get(k) for k in ['soul_x','soul_y','hp','myfight']})
 w=rg_control.advance_to_wave(timeout=8)
 log('wave',w,{k:drv.st().get(k) for k in ['soul_x','soul_y','hp','myfight']})
 if w:
  ok,why=catch_debug()
  log('catch result',ok,why,{k:drv.st().get(k) for k in ['room_name','soul_x','soul_y','hp','in_battle','myfight']})
 hotnav.shot('runs/devin_swe1/catch_debug_end.png')
if __name__=='__main__':main()
