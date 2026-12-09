import sys,time,subprocess,os
sys.path.insert(0,'env')
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp

def log(*a):print(*a,flush=True)
# Launch through Steam per operator rule; trailing args select patched data.
steam=r'C:/Program Files (x86)/Steam/steam.exe'
if os.path.exists(steam):
    subprocess.Popen([steam,'-applaunch','391540','-game','data_bench.win'],creationflags=subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.DETACHED_PROCESS)
else:
    gd=r'C:/Program Files (x86)/Steam/steamapps/common/Undertale'
    subprocess.Popen([gd+r'/UNDERTALE.exe','-game','data_bench.win'],cwd=gd,creationflags=subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.DETACHED_PROCESS)
log('launched')
env=None;t0=time.time()
while time.time()-t0<45:
    try:
        env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
        env._attach();break
    except Exception as e:
        if int(time.time()-t0)%5==0:log('attach retry',type(e).__name__,str(e)[:80])
        time.sleep(.4)
if env is None:log('attach failed');sys.exit(1)
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
log('attached pid',env._pid)
# Press z immediately through bridge in case the boot intro is present; harmless if FFFFF jumps straight to room_f_start.
obs=None
for i in range(20):
    try:
        st=env.ipc.wait_state(timeout=3);obs=env._obs(st);break
    except Exception:time.sleep(.2)
if obs is None:log('no state');sys.exit(1)
for i in range(12):
    s=obs['state'];log('bootstate',i,s.get('room_name'),s.get('frame'),s.get('plot'),s.get('hp'))
    if str(s.get('room_name')).startswith('room_f') or s.get('room_name') in ('room_emptywhite','room_emptyblack'):break
    try:
        obs=env.press('z',4);time.sleep(.08);obs=env.step({'keys':{},'hold_frames':8})[0]
    except Exception as e:log('presserr',e);time.sleep(.2)
# leave resumed for real-time driver
try:env.resume()
except Exception:pass
log('boot final',obs['state'].get('room_name'),obs['state'].get('frame'),obs['state'].get('plot'))
