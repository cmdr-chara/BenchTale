"""interactive-stepped shop driver: each CLI arg batch executes, screenshots after."""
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
def stepwait(fr=5):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
def key(k,holds=4):
    global obs
    obs=env.press(k,holds)
    time.sleep(0.3)
    stepwait(4)
batch=sys.argv[1] if len(sys.argv)>1 else ''
for ch in batch:
    if ch=='z':key('z')
    elif ch=='x':key('x')
    elif ch=='u':key('up',3)
    elif ch=='d':key('down',3)
    elif ch=='l':key('left',3)
    elif ch=='r':key('right',3)
    elif ch=='w':time.sleep(1)
snap('xstep')
print('room',S().get('room_name'),'gold',S().get('gold'),'items',S().get('items_csv'))
