import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv

def runs(mask):
 out=[]
 for i,v in enumerate(mask):
  if v and (not out or i>out[-1][1]+1):out.append([i,i])
  elif v:out[-1][1]=i
 return [(a,b) for a,b in out if b-a>=1]

def scan(sc,y=280):
 cyan=[];orange=[];red=[]
 for x in range(sc.shape[1]):
  r,g,b=map(int,sc[y,x])
  cyan.append(b>170 and g>80 and r<100)
  orange.append(r>170 and 50<g<190 and b<120)
  red.append(r>180 and g<100 and b<100)
 return runs(cyan),runs(orange),runs(red)

drv.attach();print('start',drv.pos(),drv.st().get('hp'),flush=True)
last=None;t0=time.time()
while time.time()-t0<12:
 obs=drv.env._obs(drv.env.ipc.wait_state(timeout=3));sc=obs['screen']
 c,o,r=scan(sc)
 tup=(c,o,r)
 if tup!=last:
  print('%.2f'%(time.time()-t0),'C',c,'O',o,'R',r,'pos',drv.pos(),'hp',drv.st().get('hp'),flush=True);last=tup
 time.sleep(.04)
