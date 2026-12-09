"""supervised fight: escape, walk, then fight with verbose state logging each step.
heal-first policy. writes every menu state to log for debugging."""
import sys,ast,time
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
def parse_blt(b):
    if isinstance(b,list):return b
    try:
        v=ast.literal_eval(str(b))
        return v if isinstance(v,list) else []
    except Exception:return []
out=open('runs/devin_swe1/xsuper.log','w')
def log(*a):
    m=' '.join(str(x) for x in a);print(m,flush=True);out.write(m+'\n');out.flush()
def press(k,n=3):
    global obs
    obs=env.press(k,n)
def stepwait(fr=4):
    global obs
    obs=env.step({'keys':{},'hold_frames':fr})[0]
def hold(d,n):
    global obs
    obs=env.step({'keys':{d:True},'hold_frames':n})[0]
def zmash(times=6):
    for _ in range(times):
        press('z',3)
        time.sleep(0.4)
def room():return S().get('room_name')
def inbattle():return S().get('in_battle') in (1,'1',True)
def hp():
    h=S().get('hp')
    try:return int(h)
    except Exception:return 0
# escape
zmash(3)
for d,n in [('left',10),('down',10),('left',6),('down',8)]:
    for _ in range(n):
        hold(d,10)
        if room()!='room_tundra_garage':break
    if room()!='room_tundra_garage':break
log('escaped to',room())
# walk east
weave=0
for i in range(200):
    if inbattle():log('BATTLE at step',i);break
    hold('right',11)
    if i%4==3:press('z',3)
    if room()=='room_tundra_town' and i%6==5:
        hold('up' if weave%2 else 'down',7)
        weave+=1
    time.sleep(0.02)
log('walk end inbattle',inbattle())
snap('xsup_entry')
