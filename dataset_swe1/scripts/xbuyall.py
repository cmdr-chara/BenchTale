"""full restock: buy 3 bisicles + 4 buns, exit shop."""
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
    time.sleep(0.4)
def stepwait(fr=5):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
def zz():
    press('z',4)
    stepwait(5)
# walk up to counter
for _ in range(4):
    hold('up',11)
# talk
zz()
snap('xb_menu')
# cursor should start in buy list on tough glove; down x2 to bisicle
for _ in range(2):
    press('down',3)
    time.sleep(0.25)
stepwait(4)
# buy 3 bisicles: z z each
for i in range(3):
    zz();zz()
    log('bisicle',i+1,'gold',S().get('gold'))
# down once to cinnamon bun
press('down',3)
time.sleep(0.3)
stepwait(4)
snap('xb_bun')
for i in range(4):
    zz();zz()
    log('bun',i+1,'gold',S().get('gold'))
log('items',S().get('items_csv'),'gold',S().get('gold'))
snap('xb_done')
