import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav
from undertale_bench.ipc import _os_key
hotnav.attach()
def logp(*a):print(*a,flush=True)
def settle(timeout=4):
 t0=time.time()
 while time.time()-t0<timeout:
  s=drv.st()
  if s.get('dialogue') or s.get('choicer'):hotnav.tapz(.3);continue
  if not s.get('interact') and s.get('mv')==1:
   # stable?
   p1=drv.pos();time.sleep(.35);p2=drv.pos()
   if p1==p2:return
  time.sleep(.1)
def move(dirkey,sec):
 logp('move',dirkey,'from',drv.pos())
 _os_key(dirkey,True)
 t0=time.time()
 while time.time()-t0<sec:
  s=drv.st()
  if s.get('interact') or s.get('mv')==0:break
  if s.get('dialogue') or s.get('choicer'):break
  if drv.st().get('room')!=163:break
  time.sleep(.1)
 _os_key(dirkey,False)
 settle()
 logp('  landed',drv.pos(),'room',drv.st().get('room'))
# Scarlettail sequence: left,down,down,up,down,left,up,up,left
seq=[('left',1.6),('down',1.2),('down',1.2),('up',1.2),('down',1.2),('left',1.6),('up',1.2),('up',1.2),('left',1.6)]
for d,sec in seq:
 if drv.st().get('room')!=163:logp('LEFT ROOM');break
 move(d,sec)
logp('END',drv.pos(),'room',drv.st().get('room'),drv.st().get('room_name'))
hotnav.shot('runs/rpuzzle_after_seq.png')
