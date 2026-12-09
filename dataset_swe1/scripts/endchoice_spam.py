import sys,time
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import drv
from flowey_auto import combo,latest_scan

def log(*a): print(*a,flush=True)

drv.attach(); ipc=drv.env.ipc
start=time.time();phase=0;lastlog=0;lastroom=drv.st().get('room_name')
# Flowey's spare choice is intentionally repetitive: keep the soul moving right
# into MERCY every time the choice respawns, and use slow z edges both to activate
# MERCY and to advance his intervening dialogue. Never touch left/FIGHT.
while time.time()-start<240:
    phase=(phase+1)%5
    keys={'right':True}
    if phase in (0,1): keys['z']=True
    combo(ipc,keys,['scan'],wait=True)
    if time.time()-lastlog>2:
        objs,vals=latest_scan(ipc)
        s=drv.st();log('t',round(time.time()-start,1),'room',s.get('room_name'),'frame',s.get('frame'),'kills',s.get('kills'),'heart',objs.get('obj_fakeheart'),'bt',objs.get('obj_anybt'),'n',len(objs),'keys',keys)
        lastlog=time.time()
    rn=drv.st().get('room_name')
    if rn!=lastroom:
        log('ROOMCHANGE',lastroom,'->',rn,'frame',drv.st().get('frame'),'kills',drv.st().get('kills'))
        lastroom=rn
        if rn!='room_flowey_endchoice':break
    time.sleep(.045)
combo(ipc,{},wait=False)
log('done',drv.st().get('room_name'),drv.st().get('kills'))
