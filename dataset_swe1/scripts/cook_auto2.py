import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav,rlib
hotnav.attach()
print('start auto2',drv.pos(),'plot',drv.st().get('plot'),'dlg',drv.st().get('dialogue'),flush=True)
t0=time.time();lastlog=0;control=False
while time.time()-t0<180:
 s=drv.st()
 if s.get('in_battle'):
  print('unexpected battle flee',flush=True);rlib.flee2();continue
 # interactive control returns after plot134 at con42
 if not s.get('interact') and s.get('mv')==1 and not (s.get('dialogue') or s.get('choicer')):
  control=True;print('CONTROL RETURNED',round(time.time()-t0,1),drv.pos(),'plot',s.get('plot'),flush=True);break
 if s.get('dialogue') or s.get('choicer'):
  hotnav.tapz(.11)
 else:
  time.sleep(.2)
 if time.time()-lastlog>10:
  print('cutscene2',round(time.time()-t0,1),'pos',drv.pos(),'plot',s.get('plot'),'dlg',s.get('dialogue'),'in',s.get('interact'),flush=True);lastlog=time.time()
hotnav.shot('runs/cooking_control2.png')
print('ENDPHASE',control,drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'dlg',drv.st().get('dialogue'),'in',drv.st().get('interact'),flush=True)
