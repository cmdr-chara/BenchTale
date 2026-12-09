import sys,time
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import drv
from undertale_bench.ipc import _os_key,_focus_game

def key(k,sec=.045,pause=.16):_os_key(k,True);time.sleep(sec);_os_key(k,False);time.sleep(pause)
def log(*a):print(*a,flush=True)
drv.attach();_focus_game();time.sleep(.15)
lastroom=None;t0=time.time()
while time.time()-t0<420:
    s=drv.st();rn=s.get('room_name')
    if rn!=lastroom:
        log('room',rn,'frame',s.get('frame'),'myfight',s.get('myfight'),'kills',s.get('kills'))
        lastroom=rn
    if rn!='room_battle':
        log('left battle-cutscene room',rn);break
    key('z')
log('done',drv.st().get('room_name'))
