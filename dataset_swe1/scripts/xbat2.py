import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np,time
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
import win32gui
from PIL import Image
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=4,battle_step_frames=4)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def snap(name):
    scr=np.array(obs['screen'])
    Image.fromarray(scr).save(f'runs/devin_swe1/{name}.png')
def stt():return obs['state']
print('start',stt()['room_name'],'inbattle',stt()['in_battle'])
# press right (FIGHT->ACT), then z
obs=env.step({'keys':{'right':True},'hold_frames':4})[0]
obs=env.step({'keys':{},'hold_frames':6})[0]
snap('xb2_right')
print('after right myfight',stt()['myfight'])
obs=env.step({'keys':{'z':True},'hold_frames':4})[0]
obs=env.step({'keys':{},'hold_frames':10})[0]
snap('xb2_act')
print('after z state msg tail',str(stt().get('msg'))[-120:])
