import sys,time
sys.path.insert(0,'env')
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
from undertale_bench.ipc import _os_key,_focus_game

env=None

# Correct arrow injection for this Windows runtime: keybd_event letters work,
# but keyboard_check_direct arrows only respond to scan-code SendInput.
import ctypes
from ctypes import wintypes
class _KIN(ctypes.Structure):_fields_=[('wVk',wintypes.WORD),('wScan',wintypes.WORD),('dwFlags',wintypes.DWORD),('time',wintypes.DWORD),('dwExtraInfo',ctypes.c_size_t)]
class _MIN(ctypes.Structure):_fields_=[('dx',wintypes.LONG),('dy',wintypes.LONG),('mouseData',wintypes.DWORD),('dwFlags',wintypes.DWORD),('time',wintypes.DWORD),('dwExtraInfo',ctypes.c_size_t)]
class _HIN(ctypes.Structure):_fields_=[('uMsg',wintypes.DWORD),('wParamL',wintypes.WORD),('wParamH',wintypes.WORD)]
class _IU(ctypes.Union):_fields_=[('ki',_KIN),('mi',_MIN),('hi',_HIN)]
class _II(ctypes.Structure):_fields_=[('type',wintypes.DWORD),('u',_IU)]
_ARROW_SC={'up':0x48,'down':0x50,'left':0x4b,'right':0x4d}
def sendinput_arrow(k,down):
    scan=_ARROW_SC.get(k)
    if scan is None:
        _os_key(k,down);return
    x=_II();x.type=1;x.u.ki=_KIN(0,scan,8|1|(0 if down else 2),0,0)
    ctypes.windll.user32.SendInput(1,ctypes.byref(x),ctypes.sizeof(x))
def topmost():
    try:
        import win32gui,win32process
        found=[]
        def cb(hwnd,out):
            if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':out.append(hwnd)
        win32gui.EnumWindows(cb,found)
        if found:
            win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x0001|0x0002)
    except Exception:pass
def attach():
    global env
    env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=6,battle_step_frames=3)
    env._attach()
    for _ in range(20):
        try:_susp.resume(env._pid)
        except Exception:pass
    env._paused=False
    env._obs(env.ipc.wait_state(timeout=10))
    topmost()
    _focus_game()

def st():return env.ipc.read_state() or {}
def pos():
    s=st();return (s.get('px'),s.get('py'))
def osk(k,sec):
    sendinput_arrow(k,True); time.sleep(sec); sendinput_arrow(k,False); time.sleep(0.07)
def tap(k,d=0.3):
    _os_key(k,True); time.sleep(0.08); _os_key(k,False); time.sleep(d)
def flee():
    t0=time.time()
    last=None;sc2=0
    while time.time()-t0<110:
        s=st()
        if not s.get('in_battle'):return True
        sx,sy=s.get('soul_x'),s.get('soul_y')
        if sx is None:time.sleep(0.3);continue
        cur=(sx,sy)
        if cur==last:sc2+=1
        else:sc2=0
        last=cur
        if sy==446:
            if sx in (40,193,353):tap('right')
            elif sx==508:
                tap('z');time.sleep(0.7);tap('down');time.sleep(0.2);tap('z');time.sleep(1.3)
        elif sx==64 and sy and sy<400:
            if sc2>5:tap('x');time.sleep(0.3)
            elif sy==310:tap('z');time.sleep(1.3)
            else:tap('down')
        else:tap('z',0.12)
    return False
def ib():return (st().get('in_battle') or 0)==1
def steer(tx,ty,maxit=40,tol=4):
    for it in range(maxit):
        if ib():flee()
        x,y=pos()
        if x is None:time.sleep(0.15);continue
        dx,dy=tx-x,ty-y
        if abs(dx)<=tol and abs(dy)<=tol:return True
        if abs(dx)>=abs(dy):osk('right' if dx>0 else 'left',0.14)
        else:osk('down' if dy>0 else 'up',0.14)
    return False
def shot(path='runs/devin_swe1/xdbg.png'):
    from PIL import Image
    import numpy as np
    obs=env._obs(env.ipc.wait_state(timeout=10))
    sc=np.ascontiguousarray(obs['screen'])
    Image.fromarray(sc).convert('RGB').resize((1280,960),Image.NEAREST).save(path)
    return obs['state']
