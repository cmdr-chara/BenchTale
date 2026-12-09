import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
obs=env._obs(env.ipc.wait_state(timeout=15))
def S():return obs['state']
out=open('runs/devin_swe1/xwalk.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def hold(d,n):
    global obs
    obs=env.step({'keys':{d:True},'hold_frames':n})[0]
def press(k):
    global obs
    obs=env.press(k,3)
    time.sleep(0.3)
    obs=env.step({'keys':{},'hold_frames':3})[0]
for i in range(230):
    if S().get('in_battle'):log('BATTLE at step',i);break
    hold('right',11)
    if i%4==3:press('z')
    time.sleep(0.02)
log('walk end room',S().get('room_name'),'inbattle',S().get('in_battle'))
