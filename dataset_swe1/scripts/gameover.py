import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
drv.attach()
for i in range(40):
    if drv.st().get('room_name')!='room_gameover':break
    _focus_game();time.sleep(0.05)
    _os_key('z',True);time.sleep(0.12);_os_key('z',False);time.sleep(0.7)
print('post-reload',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),flush=True)
