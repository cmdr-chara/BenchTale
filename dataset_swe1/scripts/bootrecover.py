import sys,time,os
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _focus_game
drv.attach()
print('start',drv.st().get('room_name'),drv.pos(),drv.st().get('plot'),flush=True)
t0=time.time()
lastshot=0
for i in range(100):
    s=drv.st()
    if i%10==0:
        print(i,round(time.time()-t0,1),s.get('room_name'),drv.pos(),'plot',s.get('plot'),'dlg',s.get('dialogue'),'inter',s.get('interact'),flush=True)
    if s.get('room_name') not in ('room_introstory','room_titlescreen','room_mainmenu',None):
        print('recovered-ish',s.get('room_name'),drv.pos(),'plot',s.get('plot'),flush=True);break
    _focus_game()
    drv.tap('z',0.35)
    time.sleep(0.25)
    if time.time()-lastshot>8:
        drv.shot('runs/devin_swe1/bootrec_%02d.png'%i)
        lastshot=time.time()
print('final',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),flush=True)
drv.shot('runs/devin_swe1/bootrec_final.png')
