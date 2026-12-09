import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv,nav
drv.attach()
drv.shot('runs/devin_swe1/w7entry.png')
print('start',drv.pos(),drv.st().get('room_name'),flush=True)
# march east in increments, screenshotting along the way
t0=time.time()
targetx=1060
while time.time()-t0<300:
    s=drv.st()
    if s.get('in_battle'):
        print('battle - fleeing',flush=True);drv.flee();continue
    if s.get('dialogue'):
        print('dialogue - advancing',flush=True);drv.tap('z',0.4);continue
    p=drv.pos()
    if p[0] is None:time.sleep(0.2);continue
    x,y=p
    if x>=targetx:
        print('reached east x%d y%d'%(x,y),flush=True);break
    # hold right, slight bias to row 150 (middle of door rows 120-160)
    keys=['right']
    if y<148:keys.append('down')
    elif y>152:keys.append('up')
    nav.diag(keys,0.3)
    if int(time.time())%20<2:
        pass
print('pos now',drv.pos(),flush=True)
drv.shot('runs/devin_swe1/w7east_end.png')
# try pushing through door
s=drv.st();print('final',s.get('room_name'),drv.pos(),'objs',s.get('objs'),flush=True)
