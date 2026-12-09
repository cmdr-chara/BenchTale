import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav
from undertale_bench.ipc import _os_key
hotnav.attach()
def logp(*a):print(*a,flush=True)
# loop east (pocket->lower belt->peninsula->ledge)
for t in [(250,64),(250,124),(250,150),(290,170),(360,170),(440,170),(520,170),(590,170),(620,150),(620,110),(620,80),(620,49),(585,49),(581,60)]:
 r=hotnav.nav(*t,timeout=2.2)
 if r[0]!='ok' and abs(drv.pos()[0]-t[0])>60 and drv.pos()[0]<590:logp('stall',t,r);break
logp('ride start',drv.pos())
# ride west at y67 with dense z spam in switch zone x335-545
_os_key('left',True)
t0=time.time();presses=0
while time.time()-t0<9:
 p=drv.pos()
 if p[0] is None:time.sleep(.015);continue
 x,y=p
 if 335<x<545:
  _os_key('z',True);time.sleep(.05);_os_key('z',False);presses+=1
 if x<290:break
 time.sleep(.015)
_os_key('left',False)
logp('ride end',drv.pos(),'presses',presses,'plot',drv.st().get('plot'))
# handle alphys interrupt + continue; watch plot 140 / forcefield
t0=time.time()
while time.time()-t0<30:
 s=drv.st()
 if s.get('dialogue') or s.get('choicer'):
  hotnav.tapz(.3);continue
 if s.get('plot') and s['plot']>=140:logp('PLOT140');break
 if not s.get('interact'):
  p=drv.pos()
  if p[0] and p[0]<245:break
  _os_key('left',True);time.sleep(.2);_os_key('left',False)
 time.sleep(.08)
logp('post',drv.pos(),'plot',drv.st().get('plot'))
# probe forcefield
for t in [(250,64),(250,124),(200,124),(160,124)]:
 r=hotnav.nav(*t,timeout=2)
 logp('probe',t,r)
 if drv.pos()[0]<180:logp('WEST OPEN!');break
logp('final',drv.pos(),'plot',drv.st().get('plot'))
hotnav.shot('runs/fire10_final.png')
