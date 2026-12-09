import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise

def log(*a):print(*a,flush=True)
def scanbeam(sc,y=280):
 pts=[]
 for x in range(sc.shape[1]):
  r,g,b=map(int,sc[y,x])
  if (b>170 and g>80 and r<100) or (r>170 and 50<g<190 and b<120):pts.append((x,(r,g,b)))
 return pts

drv.attach();log('start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
# move east in controlled 0.35s pulses, retreat is manual if hp drops
for i in range(35):
 s0=drv.st();hp0=s0.get('hp');p0=drv.pos()
 precise.setdir(1,0);time.sleep(.35);precise.rel();time.sleep(.08)
 corenav.handle_blockers()
 s=drv.st();p=drv.pos()
 obs=drv.env._obs(drv.env.ipc.wait_state(timeout=2));beam=scanbeam(obs['screen'])
 log('pulse',i,p0,'->',p,'hp',hp0,'->',s.get('hp'),'room',s.get('room_name'),'beamn',len(beam),'beamfirst',beam[:8],'plot',s.get('plot'))
 if i%5==0 or s.get('hp')!=hp0 or s.get('room_name')!='room_fire_core_laserfun':drv.shot('runs/devin_swe1/laser_run_%02d.png'%i)
 if s.get('room_name')!='room_fire_core_laserfun' or s.get('hp')<=4:break
drv.shot('runs/devin_swe1/laser_run_end.png')
log('end',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'objs',drv.st().get('objs'))
