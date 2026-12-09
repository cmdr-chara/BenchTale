"""Lightweight live-game controller: reads bench_state.json, injects scan-code arrows + z/x/c.
Never attaches/suspends. Every wait bounded."""
import json,os,time,ctypes
from ctypes import wintypes
STATE=os.path.expandvars(r'%LOCALAPPDATA%\UNDERTALE\bench_state.json')
class _KIN(ctypes.Structure):_fields_=[('wVk',wintypes.WORD),('wScan',wintypes.WORD),('dwFlags',wintypes.DWORD),('time',wintypes.DWORD),('dwExtraInfo',ctypes.c_size_t)]
class _MIN(ctypes.Structure):_fields_=[('dx',wintypes.LONG),('dy',wintypes.LONG),('mouseData',wintypes.DWORD),('dwFlags',wintypes.DWORD),('time',wintypes.DWORD),('dwExtraInfo',ctypes.c_size_t)]
class _HIN(ctypes.Structure):_fields_=[('uMsg',wintypes.DWORD),('wParamL',wintypes.WORD),('wParamH',wintypes.WORD)]
class _IU(ctypes.Union):_fields_=[('ki',_KIN),('mi',_MIN),('hi',_HIN)]
class _II(ctypes.Structure):_fields_=[('type',wintypes.DWORD),('u',_IU)]
SC={'up':0x48,'down':0x50,'left':0x4b,'right':0x4d,'z':0x2c,'x':0x2d,'c':0x2e}
def key(k,down):
    scan=SC[k]
    if k in 'zxc':
        vk={'z':0x5A,'x':0x58,'c':0x43}[k]
        x=_II();x.type=1;x.u.ki=_KIN(vk,0,(0 if down else 2),0,0)
    else:
        flags=8|1|(0 if down else 2)
        x=_II();x.type=1;x.u.ki=_KIN(0,scan,flags,0,0)
    ctypes.windll.user32.SendInput(1,ctypes.byref(x),ctypes.sizeof(x))
def focus():
    import win32gui,win32con
    hs=[]
    def cb(h,e):
        if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h)=='UNDERTALE':hs.append(h)
    win32gui.EnumWindows(cb,None)
    if hs:
        win32gui.SetWindowPos(hs[0],-1,0,0,0,0,win32con.SWP_NOMOVE|win32con.SWP_NOSIZE)
        try:win32gui.SetForegroundWindow(hs[0])
        except Exception:pass

def st():
    try:
        with open(STATE,encoding='utf8') as f:return json.load(f)
    except Exception:return {}
def pos():
    s=st();return s.get('px'),s.get('py')
def room():return st().get('room_name')
def hold(keys,sec):
    focus()
    for k in keys:key(k,True)
    time.sleep(sec)
    for k in reversed(list(keys)):key(k,False)
    time.sleep(0.025)
def tap(k='z',pause=0.12):
    focus();key(k,True);time.sleep(0.055);key(k,False);time.sleep(pause)
def waitposchange(before,timeout=1.0):
    t=time.time()
    while time.time()-t<timeout:
        p=pos()
        if p!=before:return p
        time.sleep(0.03)
    return pos()
def shot(path):
    import win32gui
    from PIL import ImageGrab
    hs=[]
    def cb(h,e):
        if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h)=='UNDERTALE':hs.append(h)
    win32gui.EnumWindows(cb,None)
    l,t,r,b=win32gui.GetWindowRect(hs[0])
    ImageGrab.grab(bbox=(l,t,r,b)).save(path)
def log(*a):print(*a,flush=True)
