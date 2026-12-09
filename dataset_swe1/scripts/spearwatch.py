import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,diag,fleeif,dead
import numpy as np
from PIL import Image
drv.attach()
log('start',drv.pos(),drv.st().get('room_name'),'hp',drv.st().get('hp'))
# rapid state+screenshot capture for 20s without moving (standing), then 15s while moving east
def capture(tag,dur):
    t0=time.time();n=0
    hp0=drv.st().get('hp')
    rows=[]
    while time.time()-t0<dur:
        s=drv.st()
        if dead():log('DIED during capture');return rows
        if s.get('in_battle'):
            log('battle interrupt');drv.flee();continue
        n+=1
        obs=drv.env._obs(drv.env.ipc.wait_state(timeout=5))
        sc=np.ascontiguousarray(obs['screen'])
        Image.fromarray(sc).convert('RGB').resize((640,480),Image.NEAREST).save('runs/devin_swe1/sw_%s_%02d.png'%(tag,n))
        rows.append((time.time()-t0,n,s.get('hp'),s.get('px'),s.get('py')))
        log('cap',tag,n,'hp',s.get('hp'),'pos',s.get('px'),s.get('py'))
    return rows
# first move to a mid-room position fast if early
log('phase standing')
capture('stand',14)
log('phase moving east')
t0=time.time()
while time.time()-t0<14:
    if dead():break
    if drv.ib():drv.flee();continue
    diag(['right'],0.15)
print('done',flush=True)
