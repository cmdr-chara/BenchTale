import sys
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import numpy as np,time
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
import win32gui
env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=2,battle_step_frames=2)
env._attach()
for _ in range(40):
    try:_susp.resume(env._pid)
    except Exception:pass
env._paused=False
st=env.ipc.wait_state(timeout=15)
obs=env._obs(st)
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
found=[]
win32gui.EnumWindows(cb,found)
if found:
    try:win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
    except Exception:pass
scr=np.array(obs['screen'])
from PIL import Image
Image.fromarray(scr).save('runs/devin_swe1/xbat1.png')
s=obs['state']
print('room',s['room_name'],'in_battle',s['in_battle'],'myfight',s['myfight'],'hp',s['hp'],'dialogue',s.get('dialogue'),'intr',s.get('intr'))
print('msg tail',str(s.get('msg'))[-200:])
