import sys,time,os
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import drv
from flowey_auto import combo,latest_scan

def log(*a): print(*a,flush=True)

drv.attach();ipc=drv.env.ipc
start=time.time();phase=0;lastlog=0;lastroom=drv.st().get('room_name')
# The neutral ending is a scripted phone call followed by Flowey's pacifist hint.
# There are no movement choices here; z only completes/advances typewriter lines.
while time.time()-start<900:
    phase=(phase+1)%4
    keys={'z':True} if phase in (0,1) else {}
    try: combo(ipc,keys,wait=True,timeout=2)
    except Exception as e:
        log('combo err',repr(e))
        try:drv.attach();ipc=drv.env.ipc
        except Exception:pass
    if time.time()-lastlog>4:
        s=drv.st()
        objs,_=latest_scan(ipc)
        log('t',round(time.time()-start,1),'room',s.get('room_name'),'frame',s.get('frame'),'kills',s.get('kills'),'objs',sorted(objs)[:12],'z',bool(keys.get('z')))
        lastlog=time.time()
    rn=drv.st().get('room_name')
    if rn!=lastroom:
        log('ROOMCHANGE',lastroom,'->',rn,'frame',drv.st().get('frame'),'kills',drv.st().get('kills'))
        lastroom=rn
        if rn=='room_emptyblack':
            log('reached emptyblack; ending driver complete')
            break
    # game_restart can invalidate the process/bridge; keep going if attach still works.
    time.sleep(.028)
try:combo(ipc,{},wait=False)
except Exception:pass
log('done',drv.st().get('room_name'),drv.st().get('kills'))
