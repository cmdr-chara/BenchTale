"""test: stand completely still during wave 1, measure hp loss. blue bones don't hit stationary souls?"""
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
def log(*a):print(*a,flush=True)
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
        time.sleep(0.35)
def room():return S().get('room_name')
def inbattle():return S().get('in_battle') in (1,'1',True)
# escape garage
zmash(4)
for d,n in [('left',10),('down',10),('left',6),('down',8)]:
    for _ in range(n):
        hold(d,10)
        if room()!='room_tundra_garage':break
    if room()!='room_tundra_garage':break
log('escaped',room())
# walk east
weave=0
for i in range(200):
    if inbattle():log('BATTLE step',i);break
    hold('right',11)
    if i%4==3:press('z',3)
    if room()=='room_tundra_town' and i%6==5:
        hold('up' if weave%2 else 'down',7)
        weave+=1
    time.sleep(0.02)
log('inbattle',inbattle())
# advance intro
zmash(5)
# get to wave: select check quickly via os arrows? no - just press z through whatever, the wave comes after act selection
# simpler: zmash until soul in box
for j in range(60):
    sx,sy=S().get('soul_x'),S().get('soul_y')
    mf=S().get('myfight')
    if sx is not None and sx>-100 and sy is not None and 255<(sy or 0)<430 and mf not in (2,'2'):
        log('wave entered hp',S().get('hp'))
        break
    press('z',4)
    time.sleep(0.3)
    stepwait(3)
# STAND STILL - measure hp over the wave
hp0=S().get('hp')
log('standstill test start hp',hp0)
for i in range(300):
    obs=env.step({'keys':{},'hold_frames':5})[0]
    s=S()
    sx,sy=s.get('soul_x'),s.get('soul_y')
    if i%40==0:
        log('still',i,'hp',s.get('hp'),'soul',sx,sy,'blt',len(parse_blt(s.get('blt'))))
    if sy==446:
        log('wave ended iter',i,'hp',hp0,'->',s.get('hp'))
        break
    if not inbattle():
        log('battle over')
        break
log('test end hp',S().get('hp'))
snap('xstill_end')
