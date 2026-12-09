import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav,rlib
from undertale_bench.ipc import _os_key
hotnav.attach()
print('start',drv.pos(),drv.st().get('plot'),flush=True)
# walk into the cooking-show trigger
for t in [(60,350),(120,340),(132,337),(150,340)]:
 r=hotnav.nav(*t,timeout=3,room='room_fire_cookingshow')
 print('approach',t,r,drv.pos(),'in',drv.st().get('interact'),flush=True)
 if drv.st().get('interact'):break
# autopilot cutscene: confirm text when present, otherwise wait through timed cinematic beats.
t0=time.time();lastlog=0;control=False
while time.time()-t0<180:
 s=drv.st()
 if s.get('in_battle'):
  print('unexpected battle, fleeing',flush=True);rlib.flee2();continue
 if not s.get('interact') and s.get('mv')==1 and not (s.get('dialogue') or s.get('choicer')):
  control=True;print('CONTROL RETURNED',round(time.time()-t0,1),drv.pos(),'plot',s.get('plot'),flush=True);break
 if s.get('dialogue') or s.get('choicer'):
  hotnav.tapz(.11)
 else:
  time.sleep(.2)
 if time.time()-lastlog>10:
  print('cutscene',round(time.time()-t0,1),'pos',drv.pos(),'plot',s.get('plot'),'dlg',s.get('dialogue'),'in',s.get('interact'),flush=True);lastlog=time.time()
hotnav.shot('runs/cooking_control1.png')
print('ENDPHASE',control,drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'dlg',drv.st().get('dialogue'),'in',drv.st().get('interact'),flush=True)
