import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv,nav
drv.attach()
print('start',drv.pos(),drv.st().get('room_name'),flush=True)
# DoorC arrivals can spawn low on the vertical pier. First climb to the upper
# east-west walkway; otherwise the east weave jitters back through doorB.
_p=drv.pos()
if _p[0] is not None and _p[1]>210:
    print('low spawn - climbing to upper pier first',flush=True)
    nav.nav(180,145,timeout=35)
    print('after climb',drv.pos(),flush=True)
t0=time.time()
lastx=None;progtime=time.time()
probe_offset=0  # vertical detour state
while time.time()-t0<240:
    s=drv.st()
    if s.get('in_battle'):
        print('battle - fleeing @',drv.pos(),flush=True);drv.flee();continue
    if s.get('dialogue'):
        print('dialogue - advancing @',drv.pos(),flush=True);drv.tap('z',0.4);continue
    p=drv.pos()
    if p[0] is None:time.sleep(0.2);continue
    x,y=p
    if x>=1070:
        print('reached east x%d y%d'%(x,y),flush=True);break
    if s.get('room_name')!='room_water7':
        print('ROOM CHANGED:',s.get('room_name'),p,flush=True);break
    if lastx is None or x>lastx+2:
        lastx=x;progtime=time.time();probe_offset=0
    stuck=time.time()-progtime>1.6
    if not stuck:
        nav.diag(['right'],0.3)
    else:
        # stuck: weave. try progressively larger vertical detours alternating down/up
        probe_offset+=1
        dy=[(20,1),(20,-1),(50,1),(50,-1),(90,1),(90,-1)][min(probe_offset-1,5)]
        print('stuck at x%d y%d - detour %s'%(x,y,dy),flush=True)
        key='down' if dy[1]>0 else 'up'
        # move vertically while holding right, in small bursts, stopping if x advances
        moved=0
        for _ in range(int(dy[0]/6)):
            nav.diag(['right',key],0.25)
            p2=drv.pos()
            if p2[0] and p2[0]>x+2:break
        progtime=time.time()  # give east push a fresh chance
print('pos now',drv.pos(),flush=True)
drv.shot('runs/devin_swe1/w7end.png')
s=drv.st();print('final',s.get('room_name'),drv.pos(),'objs',s.get('objs'),'plot',s.get('plot'),flush=True)
