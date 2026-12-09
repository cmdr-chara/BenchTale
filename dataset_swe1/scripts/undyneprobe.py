import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv,rlib
from undertale_bench.ipc import _os_key
drv.attach()
def logp(*a):print(time.strftime('%H:%M:%S'),*a,flush=True)
s=drv.st()
logp('probe start',drv.pos(),s.get('room_name'),'hp',s.get('hp'))
if s.get('room_name')!='room_water_undynebridge':
    logp('not on bridge - aborting');sys.exit()
# clean z presses facing east toward Undyne, watch msg and state
for i in range(8):
    s=drv.st()
    logp('z',i,'msg',repr((s.get('msg') or '')[-70:]),'dlg',s.get('dialogue'),'chc',s.get('choicer'),'interact',s.get('interact'))
    drv.tap('z',0.4)
    time.sleep(1.0)
    s=drv.st()
    if s.get('room_name')!='room_water_undynebridge':
        logp('ROOM CHANGED',s.get('room_name'));break
    if s.get('dialogue') or s.get('choicer') or (s.get('interact') or 0)>0:
        logp('SOMETHING ACTIVE - mashing')
        for j in range(10):
            drv.tap('z',0.2);time.sleep(0.4)
            s2=drv.st()
            logp(' mash',j,repr((s2.get('msg') or '')[-60:]),s2.get('dialogue'),s2.get('interact'))
        break
drv.shot('runs/devin_swe1/undyne_interact.png')
logp('probe end',drv.pos())
