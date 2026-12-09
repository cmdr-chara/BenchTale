"""shop full stock then SAVE - makes items permanent across reloads."""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(n):Image.fromarray(np.array(obs['screen'])).save(f'runs/devin_swe1/{n}.png')
def S():return obs['state']
def log(*a):print(*a,flush=True)
def hold(d,n):
    global obs
    obs=env.step({'keys':{d:True},'hold_frames':n})[0]
def press(k,n=4):
    global obs
    obs=env.press(k,n)
    time.sleep(0.35)
def stepwait(fr=5):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
log('start room',S().get('room_name'),'gold',S().get('gold'))
snap('xss_start')
# navigate to shop door: from spawn center walk left toward shop
# spawn is near save sparkle center. shop door: left ~5 then up
for _ in range(5):
    hold('left',11)
for _ in range(4):
    hold('up',11)
    if S().get('room_name')!='room_tundra_town':break
log('after nav1 room',S().get('room_name'))
snap('xss_nav1')
