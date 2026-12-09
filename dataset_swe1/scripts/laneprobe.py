import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv,rlib
drv.attach()
def logp(*a):print(time.strftime('%H:%M:%S'),*a,flush=True)
def fbwait(t=10):
    t0=time.time()
    while time.time()-t0<t:
        s=drv.st()
        if s.get('room_name')=='room_fastbattle':
            rlib.fastbattle_dodge_cv()
        else:return True
    return False
s=drv.st()
logp('start',drv.pos(),s.get('room_name'),'hp',s.get('hp'))
if 'undynebridge' not in (s.get('room_name') or ''):
    logp('abort');sys.exit()
results=[]
for ty in [228,236,220,176,168,212,244,184]:
    s=drv.st()
    if 'undynebridge' not in (s.get('room_name') or ''):
        logp('left bridge at lane',ty,'now in',s.get('room_name'));break
    rlib.nav(700,ty,25,timeout=8,heal=False)
    fbwait(6)
    s=drv.st()
    if 'undynebridge' not in (s.get('room_name') or ''):continue
    rlib.diag(['right'],2.5)
    x2,y2=drv.pos()
    logp('lane',ty,'end',x2,y2)
    results.append((ty,x2))
    if x2 and x2>750:
        logp('BREAKTHROUGH at y',ty);break
logp('results',results)
drv.shot('runs/devin_swe1/laneprobe_end.png')
