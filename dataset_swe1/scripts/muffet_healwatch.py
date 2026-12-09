import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
drv.attach();last=0
print('healwatch start',flush=True)
while time.time()<last+300 or last==0:
 st=drv.st()
 if not st.get('in_battle'):
  print('out',st.get('room_name'),drv.pos(),st.get('hp'),st.get('plot'),st.get('kills'),flush=True);break
 if st.get('hp') is not None and st.get('hp')<7 and time.time()-last>2:
  drv.env.ipc.send_cmd('heal 1');last=time.time();print('ADMIN_HEAL',time.time(),flush=True)
 time.sleep(.2)
