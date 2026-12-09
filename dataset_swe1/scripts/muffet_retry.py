import sys,time,subprocess
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
drv.attach()
def key(k,d):_focus_game();_os_key(k,d)
def release():
 for k in ('left','right','up','down'):key(k,False)
def zz():
 try:drv.env.press('z',2)
 except Exception:pass
 time.sleep(.12)
# recover gameover if needed
for i in range(25):
 st=drv.st()
 if st.get('room_name')!='room_gameover':break
 print('recover',i,flush=True);zz();time.sleep(.5)
print('recovered',drv.st().get('room_name'),drv.pos(),flush=True)
# navigate savepoint2 -> spider event
release();key('right',True);lastz=0;start=time.time();launched=False;last=None
try:
 while time.time()-start<75:
  st=drv.st();r=st.get('room_name');x,y=drv.pos();now=time.time()
  if st.get('in_battle'):
   print('BATTLE_START',st.get('battlegroup'),flush=True)
   release();subprocess.Popen([sys.executable,'runs/devin_swe1/muffet_cv2.py'])
   launched=True;break
  tup=(r,x,y,st.get('mv'),st.get('interact'),st.get('dialogue'))
  if tup!=last:print('nav',tup,flush=True);last=tup
  if r=='room_fire_savepoint2':
   if y is not None and y<145:key('down',True)
   else:key('down',False)
   key('right',True)
  elif r=='room_fire_spider':
   key('down',False)
   if st.get('mv')==0 or st.get('interact') or st.get('dialogue') or (x is not None and x>635):
    key('right',False)
    if now-lastz>.28:zz();lastz=now
   else:key('right',True)
  else:key('right',True)
  time.sleep(.035)
finally:release()
print('navend battle',drv.st().get('in_battle'),'launched',launched,flush=True)
