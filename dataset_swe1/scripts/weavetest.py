import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,dead
KEYS=('left','right','up','down','z','x','c','enter','shift','ctrl','f4')
def send(keys):drv.env.ipc.send_keys({k:(k in keys) for k in KEYS})
def main():
 drv.attach();log('weavetest start',drv.pos(),drv.st().get('hp'))
 held=None;lastf=None;n=0;lastlog=0
 # deterministic variable-length sawtooth, 3-14 frames per leg
 pattern=[7,11,5,13,4,9,6,14,3,8,10,12]
 legs=sum(pattern)
 try:
  t0=time.time()
  while time.time()-t0<35:
   s=drv.st();room=s.get('room_name')
   if dead():log('DIED');return 1
   if room=='room_fastbattle' or rlib.in_spearseg(s):
    send(set());held=None;log('fastbattle hp',s.get('hp'),'pos',drv.pos())
    rlib.fastbattle_dodge_gap();lastf=None;continue
   if room!='room_water_undynebridge':log('room',room,drv.pos());return 0
   f=s.get('frame');p=drv.pos()
   if f is None:time.sleep(.01);continue
   if lastf is None:lastf=f-1
   if f!=lastf:
    n+=max(0,f-lastf);lastf=f
    # phase in sawtooth cycle
    q=n%legs;acc=0;vert='down'
    for d in pattern:
     if q<acc+d:vert='down' if (pattern.index(d)%2==0) else 'up';break
     acc+=d
    # simpler: parity of cumulative segment index
    q=n%legs;seg=0;acc=0
    while q>=acc+pattern[seg%len(pattern)]:acc+=pattern[seg%len(pattern)];seg+=1
    keys={'right','down' if seg%2==0 else 'up'}
    if keys!=held:send(keys);held=keys
   if time.time()-lastlog>.5:
    log('wv',n,p,'hp',s.get('hp'),'keys',held,'mv',s.get('mv'))
    lastlog=time.time()
   time.sleep(.006)
  log('timeout',drv.pos())
  return 2
 finally:
  send(set())
if __name__=='__main__':sys.exit(main())
