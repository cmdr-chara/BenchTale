import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
drv.attach()
for i in range(180):
 st=drv.st()
 if st.get('in_battle') and st.get('myfight')==4:
  _focus_game();_os_key('z',True);time.sleep(.3);_os_key('z',False);print('LONGZ',i,flush=True)
 if not st.get('in_battle') and st.get('room_name')!='room_battle':break
 time.sleep(.5)
