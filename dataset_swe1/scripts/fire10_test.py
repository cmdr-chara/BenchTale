import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav
from undertale_bench.ipc import _os_key
hotnav.attach()
def logp(*a):print(*a,flush=True)
# loop east
for t in [(250,64),(250,124),(250,150),(290,170),(360,170),(440,170),(520,170),(590,170),(620,150),(620,110),(620,80),(620,49)]:
 r=hotnav.nav(*t,timeout=2.2)
 if r[0]!='ok' and abs(drv.pos()[0]-t[0])>60 and drv.pos()[0]<600:logp('stall at',t,r);break
logp('lane entry',drv.pos())
# west along ledge to x580 then DROP SOUTH onto belt lane y75 test
for t in [(585,49),(580,60),(580,75),(575,85)]:
 r=hotnav.nav(*t,timeout=2)
 logp('wp',t,r)
logp('belt lane test pos',drv.pos())
# try walking west at y75-85 — is belt lane walkable?
p0=drv.pos()
_os_key('left',True);time.sleep(1.5);_os_key('left',False);time.sleep(.2)
logp('west-on-belt test',p0,'->',drv.pos())
hotnav.shot('runs/fire10_onbeltlane.png')
