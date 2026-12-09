import sys,time,subprocess,os
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
from pathlib import Path
# controlled reboot after confirmed magma save; clear stale bridge state so we do not mistake it for live boot state
subprocess.run(['taskkill','/IM','UNDERTALE.exe','/F'],capture_output=True)
time.sleep(1.2)
gd=r'C:/Program Files (x86)/Steam/steamapps/common/Undertale'
subprocess.Popen([gd+r'/UNDERTALE.exe','-game','data_bench.win'],cwd=gd,creationflags=subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.DETACHED_PROCESS)
print('launched',flush=True)
# remove stale ipc files after launch but before attach
sd=Path(os.environ['LOCALAPPDATA'])/'UNDERTALE'
for name in ['bench_state.json','bench_ack.txt']:
 try:(sd/name).unlink()
 except FileNotFoundError:pass
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
env=None;t0=time.time()
while time.time()-t0<20:
 try:
  env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=3,battle_step_frames=2)
  env._attach();break
 except Exception as e:
  print('attach retry',type(e).__name__,flush=True);time.sleep(.25)
if env is None:print('ATTACH FAIL',flush=True);sys.exit(1)
for _ in range(40):
 try:_susp.resume(env._pid)
 except Exception:pass
env._paused=False
print('attached',env._pid,round(time.time()-t0,2),flush=True)
def log(*a):print(*a,flush=True)
# immediately pump z, do not trust stale/high frame state
obs=None
for i in range(100):
 try:
  st=env.ipc.wait_state(timeout=2)
  obs=env._obs(st)
  r=st.get('room_name')
  if i==0 or i%10==0:log('iter',i,'room',r,'frame',st.get('frame'),'plot',st.get('plot'))
  if r not in ('room_introstory','room_introimage','room_intromenu',None):
   log('GAMEPLAY',r,'plot',st.get('plot'),'hp',st.get('hp'),'pos',st.get('px'),st.get('py'),'items',st.get('items_csv'))
   break
  obs=env.press('z',2)
  time.sleep(.03)
  obs=env.step({'keys':{},'hold_frames':5})[0]
 except Exception as e:
  log('err',type(e).__name__,str(e)[:100]);time.sleep(.2)
else:log('never gameplay')
try:
 st=env.ipc.read_state();log('final',st.get('room_name'),st.get('frame'),st.get('plot'),st.get('hp'),st.get('px'),st.get('py'),st.get('items_csv'))
except Exception as e:log('final err',e)
