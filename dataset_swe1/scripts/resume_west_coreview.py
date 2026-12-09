import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib,qflee
from rlib import diag,dead
from PIL import Image
import numpy as np

def shot(obs,name):
    try:Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').save('runs/devin_swe1/'+name+'.png')
    except Exception as e:print('shot err',repr(e),flush=True)

drv.attach()
print('start',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'objs',drv.st().get('objs'),flush=True)
t0=time.time();cur=None;last=None;still=0
while time.time()-t0<45:
    s=drv.st();room=s.get('room_name')
    if dead():print('DEAD',flush=True);sys.exit(1)
    if room!=cur:
        print('ROOM',cur,'->',room,'pos',drv.pos(),'plot',s.get('plot'),'hp',s.get('hp'),'objs',s.get('objs'),flush=True)
        cur=room
        try:
            obs=drv.env._obs(drv.env.ipc.wait_state(timeout=3));shot(obs,'coreview_west_'+str(room))
        except Exception:pass
        if room!='room_fire_mewmew2':
            print('EXITED_COREVIEW',room,drv.pos(),flush=True);sys.exit(0)
    if s.get('in_battle'):
        print('battle',s.get('battlegroup'),'hp',s.get('hp'),flush=True)
        qflee.flee();print('postbattle hp',drv.st().get('hp'),flush=True);continue
    if s.get('dialogue') or s.get('choicer'):
        print('text',s.get('dialogue'),s.get('choicer'),(s.get('msg') or '')[-100:],flush=True)
        drv.tap('z',.2);time.sleep(.25);continue
    p=drv.pos()
    if p[0] is None:time.sleep(.15);continue
    x,y=p
    # doorA spans west edge x<0 rows y120-160. Keep centered in y140 and push west.
    keys=['left']
    if y<136:keys.append('down')
    elif y>146:keys.append('up')
    diag(keys,.24)
    p2=drv.pos()
    if p2==p:still+=1
    else:still=0
    if still>=5:
        # unstick by brief vertical probing but never reverse eastward far
        print('stuck',p,'probe',still,flush=True)
        diag(['left','up' if y>140 else 'down'],.28)
        still=0
    if x<15 and 118<=y<=162:
        # final pressure into the edge trigger
        diag(['left'],.5)
print('TIMEOUT final',drv.st().get('room_name'),drv.pos(),drv.st().get('objs'),flush=True)
sys.exit(3)
