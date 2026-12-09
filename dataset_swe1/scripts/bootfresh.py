import sys,time,subprocess,os
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import numpy as np
from PIL import Image
# controlled technical reboot: current process is a dead plot0 introstate; relaunch and press through boot immediately
subprocess.run(['taskkill','/IM','UNDERTALE.exe','/F'],capture_output=True)
time.sleep(1.5)
gd=r'C:/Program Files (x86)/Steam/steamapps/common/Undertale'
subprocess.Popen([gd+r'/UNDERTALE.exe','-game','data_bench.win'],cwd=gd,creationflags=subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.DETACHED_PROCESS)
print('launched',flush=True)
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
env=None
t0=time.time()
while time.time()-t0<25:
    try:
        env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
        env._attach()
        break
    except Exception as e:
        print('attach retry',type(e).__name__,str(e)[:80],flush=True);time.sleep(0.5)
if env is None:
    print('ATTACH FAILED',flush=True);sys.exit(1)
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
print('attached pid',env._pid,'at',round(time.time()-t0,2),flush=True)
obs=None
# wait for first state, then immediately z press sequence
for i in range(80):
    try:
        st=env.ipc.wait_state(timeout=3)
        obs=env._obs(st)
        break
    except Exception as e:
        print('state retry',type(e).__name__,flush=True)
if obs is None:
    print('NO STATE',flush=True);sys.exit(1)
def S():return obs['state']
def snap(n):
    try:Image.fromarray(np.array(obs['screen'])).convert('RGB').save('runs/devin_swe1/'+n+'.png')
    except Exception:pass
def log(*a):print(*a,flush=True)
log('firststate',S().get('room_name'),S().get('frame'),S().get('plot'))
snap('bootfresh_first')
lastroom=None
for i in range(40):
    r=S().get('room_name')
    if r!=lastroom:log('roomnow',r,'frame',S().get('frame'),'iter',i);lastroom=r
    if r not in ('room_introstory','room_introimage','room_intromenu'):
        log('GAMEPLAY',r,'plot',S().get('plot'),'hp',S().get('hp'),'pos',S().get('px'),S().get('py'),'items',S().get('items_csv'))
        snap('bootfresh_gameplay')
        break
    # z tap via bridge, then let frames run
    try:
        obs=env.press('z',4)
        time.sleep(0.08)
        obs=env.step({'keys':{},'hold_frames':10})[0]
    except Exception as e:
        log('input err',type(e).__name__,str(e)[:100]);time.sleep(0.3)
    if i%5==0:
        log('z',i,S().get('room_name'),'frame',S().get('frame'),'plot',S().get('plot'))
        snap('bootfresh_%02d'%i)
else:
    log('never left boot rooms')
log('final',S().get('room_name'),S().get('plot'),S().get('hp'),S().get('px'),S().get('py'),S().get('items_csv'))
