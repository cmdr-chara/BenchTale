import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav
from undertale_bench.ipc import _os_key
hotnav.attach()
def logp(*a):print(*a,flush=True)
# phase 1: pocket -> lower belt -> peninsula -> upper lane entry (x620,y75-85)
logp('start',drv.pos())
for t in [(250,64),(250,124),(250,150),(290,170),(360,170),(440,170),(520,170),(590,170),(620,150),(620,110),(620,80)]:
 r=hotnav.nav(*t,timeout=2.2)
 logp('wp',t,r)
 if r[0]!='ok' and t[0]<600 and abs(drv.pos()[0]-t[0])>60:logp('navstall');break
logp('lane entry',drv.pos())
# phase 2: ride west ON THE BELT at y75-85, passive+left assist, firm z presses at switches 520/435
# get onto belt entry x605,y78 first
r=hotnav.nav(605,78,timeout=2)
logp('belt entry',r,drv.pos())
_os_key('left',True)
t0=time.time();hit=set();lastz=0
while time.time()-t0<10:
 s=drv.st()
 p=drv.pos()
 if p[0] is None:time.sleep(.02);continue
 x,y=p
 # dialogue interrupt handling: keep z tapping anyway (advances text)
 for sw in (520,435):
  if sw not in hit and abs(x-sw)<=14:
   _os_key('z',True);time.sleep(.14);_os_key('z',False)
   hit.add(sw);logp('PRESS sw',sw,'at x',x,'t',round(time.time()-t0,2))
 if x<285:break
 time.sleep(.025)
_os_key('left',False)
logp('ride end',drv.pos(),'hit',hit)
# phase 3: handle alphys interrupt dialogue, keep riding/walking west, watch for plot 140
t0=time.time()
while time.time()-t0<25:
 s=drv.st()
 if s.get('dialogue') or s.get('choicer'):
  hotnav.tapz(.35)
 else:
  p=drv.pos()
  if s.get('plot') and s.get('plot')>=140:logp('PLOT 140 REACHED');break
  if not s.get('interact'):
   # walk west gently
   _os_key('left',True);time.sleep(.25);_os_key('left',False)
  if p[0] and p[0]<240:break
 time.sleep(.1)
logp('post-ride',drv.pos(),'plot',drv.st().get('plot'),'dlg',drv.st().get('dialogue'))
hotnav.shot('runs/fire10_postride.png')
# phase 4: probe forcefield
for t in [(250,64),(250,124),(200,124),(160,124)]:
 r=hotnav.nav(*t,timeout=2)
 logp('probe',t,r)
 if drv.pos()[0]<180:logp('FORCEFIELD DOWN - WEST OPEN');break
logp('final',drv.pos(),'plot',drv.st().get('plot'))
