# verified healing: open menu (pixel-verified), ITEM, down x4 -> cinnamon bun, z, z USE
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import numpy as np
import drv
from undertale_bench.ipc import _os_key,_focus_game

def press(k,hold=0.12,post=0.3):
    _focus_game()
    time.sleep(0.04)
    _os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(post)

def whitecount():
    try:
        obs=drv.env._obs(drv.env.ipc.wait_state(timeout=6))
        sc=np.array(obs['screen'])
        h,w=sc.shape[:2]
        sx=w/640.0; sy=h/480.0
        x0,x1=int(30*sx),int(175*sx); y0,y1=int(50*sy),int(165*sy)
        reg=sc[y0:y1,x0:x1]
        if reg.ndim==3:reg=reg[:,:,:3].mean(axis=2)
        return int((reg>200).sum())
    except Exception:
        return 0

def eat_healitem(logf=lambda *a:None):
    """Open menu and eat one cinnamon bun. Returns True if an item was consumed."""
    items0=drv.st().get('items_csv') or ''
    opened=False
    for attempt in range(4):
        press('c',0.15,0.55)
        if whitecount()>1500:opened=True;break
    if not opened:
        try:
            drv.shot('runs/devin_swe1/healfail.png')
        except Exception:pass
        logf('heal: menu open fail');return False
    press('z',0.12,0.55)
    for _ in range(4):press('down',0.09,0.2)
    press('z',0.12,0.5)
    press('z',0.12,0.9)
    time.sleep(0.3)
    for _ in range(4):press('x',0.1,0.2)
    items1=drv.st().get('items_csv') or ''
    consumed = items1!=items0
    logf('heal consumed' if consumed else 'heal no-consume',items1,'hp',drv.st().get('hp'))
    return consumed
