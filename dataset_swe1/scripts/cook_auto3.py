import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav,rlib
hotnav.attach()
print('start auto3',drv.pos(),'plot',drv.st().get('plot'),'in',drv.st().get('interact'),flush=True)
t0=time.time();lastlog=0;control=False
# Let the jetpack race play out. It does not use HP; collision only changes scrolling speed.
# Advance dialogue whenever present and wait through the timed race/cinematic.
while time.time()-t0<300:
 s=drv.st()
 if s.get('in_battle'):
  print('unexpected battle flee',flush=True);rlib.flee2();continue
 if not s.get('interact') and s.get('mv')==1 and not (s.get('dialogue') or s.get('choicer')):
  control=True;print('CONTROL RETURNED',round(time.time()-t0,1),drv.pos(),'plot',s.get('plot'),flush=True);break
 if s.get('dialogue') or s.get('choicer'):
  hotnav.tapz(.11)
 else:
  time.sleep(.22)
 if time.time()-lastlog>12:
  print('jetseq',round(time.time()-t0,1),'pos',drv.pos(),'plot',s.get('plot'),'dlg',s.get('dialogue'),'in',s.get('interact'),'mv',s.get('mv'),flush=True);lastlog=time.time()
hotnav.shot('runs/cooking_done.png')
print('ENDPHASE',control,drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'dlg',drv.st().get('dialogue'),'in',drv.st().get('interact'),'mv',drv.st().get('mv'),flush=True)
