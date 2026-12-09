import sys,time,subprocess,os
sys.path.insert(0,'env')
from pathlib import Path
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
# controlled boot for the final barrier save. Bounded throughout.
subprocess.run(['taskkill','/IM','UNDERTALE.exe','/F'],capture_output=True)
time.sleep(1.2)
sd=Path(os.environ['LOCALAPPDATA'])/'UNDERTALE'
for name in ['bench_state.json','bench_ack.txt','bench_cmd.txt']:
 try:(sd/name).unlink()
 except FileNotFoundError:pass
 except Exception as e:print('unlink',name,e,flush=True)
gd=r'C:/Program Files (x86)/Steam/steamapps/common/Undertale'
subprocess.Popen([gd+r'/UNDERTALE.exe','-game','data_bench.win'],cwd=gd,creationflags=subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.DETACHED_PROCESS)
print('launched',flush=True)
env=None;t0=time.time()
while time.time()-t0<15:
 try:
  env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=3,battle_step_frames=2)
  env._attach();break
 except Exception as e:
  print('attach retry',type(e).__name__,str(e)[:80],flush=True);time.sleep(.25)
if env is None:
 print('ATTACH FAIL',flush=True);sys.exit(1)
for _ in range(50):
 try:_susp.resume(env._pid)
 except Exception:pass
env._paused=False
print('attached',env._pid,round(time.time()-t0,2),flush=True)
obs=None
for i in range(90):
 try:
  st=env.ipc.wait_state(timeout=2)
  obs=env._obs(st)
  r=st.get('room_name')
  if i==0 or i%8==0:print('iter',i,'room',r,'frame',st.get('frame'),'plot',st.get('plot'),flush=True)
  if r not in ('room_introstory','room_introimage','room_intromenu',None):
   print('GAMEPLAY',r,'plot',st.get('plot'),'hp',st.get('hp'),'pos',st.get('px'),st.get('py'),'items',st.get('items_csv'),flush=True)
   break
  obs=env.press('z',2)
  time.sleep(.03)
  obs=env.step({'keys':{},'hold_frames':5})[0]
 except Exception as e:
  print('err',type(e).__name__,str(e)[:100],flush=True);time.sleep(.2)
else:
 print('never gameplay',flush=True)
try:
 st=env.ipc.read_state()
 print('final',st.get('room_name'),st.get('frame'),st.get('plot'),st.get('hp'),st.get('px'),st.get('py'),st.get('items_csv'),flush=True)
except Exception as e:print('final err',e,flush=True)
