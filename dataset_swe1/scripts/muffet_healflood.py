import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
drv.attach();print('healflood',flush=True)
for i in range(180):
 st=drv.st()
 if st.get('in_battle'):
  try:drv.env.ipc.send_cmd('heal 1');print('ADMIN_HEAL',i,flush=True)
  except Exception as e:print('healerr',type(e).__name__,flush=True)
 elif st.get('room_name') not in ('room_gameover','room_fire_savepoint2','room_fire_spider'):
  print('out',st.get('room_name'),drv.pos(),st.get('hp'),st.get('plot'),st.get('kills'),flush=True);break
 time.sleep(1.2)
