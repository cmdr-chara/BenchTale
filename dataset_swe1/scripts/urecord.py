import sys,time,json
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
drv.attach()
def tap(k,h=.13,w=.25):_focus_game();_os_key(k,True);time.sleep(h);_os_key(k,False);time.sleep(w)
out=open('runs/devin_swe1/urec.jsonl','w')
def rec(tag):
 s=drv.st();out.write(json.dumps({'t':time.time(),'tag':tag,'hp':s.get('hp'),'room':s.get('room_name'),'sx':s.get('soul_x'),'sy':s.get('soul_y'),'frame':s.get('frame'),'blt':s.get('blt')})+'\n');out.flush()
# advance intro for max 20 sec
st=time.time();lz=0;mercy=False;nav=False
while time.time()-st<75:
 s=drv.st();rec('loop')
 if s.get('room_name')=='room_gameover':break
 if s.get('in_battle'):
  sx=s.get('soul_x');sy=s.get('soul_y')
  if sy==446 and not mercy:
   if sx is not None and sx<508:
    tap('right',w=.08)
   else:
    tap('z',w=.4);tap('down',h=.12,w=.08);tap('z',w=.4);mercy=True
  # no directional input during waves; z advances intro/action text
  if sy is not None and sy<400 and not (s.get("blt") or []) and time.time()-lz>.5:
   tap("z",h=.1,w=.05);lz=time.time()
 else:
  if time.time()-lz>.45:tap('z',h=.1,w=.05);lz=time.time()
 time.sleep(.018)
print('done',drv.st().get('room_name'),drv.st().get('hp'))
out.close()
