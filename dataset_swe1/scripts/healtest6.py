import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
import drv
from undertale_bench.ipc import _os_key,_focus_game
drv.attach()
def log(*a):print(*a,flush=True)
def press(k,hold=0.12,post=0.3):
    _focus_game()
    time.sleep(0.04)
    _os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(post)
def whitecount():
    obs=drv.env._obs(drv.env.ipc.wait_state(timeout=6))
    sc=np.array(obs['screen'])
    h,w=sc.shape[:2]
    # menu border box region in game coords (screen is 640x480): x30-175 y50-165; scale to actual
    sx=w/640.0; sy=h/480.0
    x0,x1=int(30*sx),int(175*sx); y0,y1=int(50*sy),int(165*sy)
    reg=sc[y0:y1,x0:x1]
    if reg.ndim==3:reg=reg[:,:,:3].mean(axis=2)
    return int((reg>200).sum())
log('white baseline (field):',whitecount())
opened=False
for attempt in range(5):
    press('c',0.15,0.55)
    wc=whitecount()
    log('attempt',attempt+1,'white',wc)
    if wc>200:opened=True;break
if not opened:log('FAIL open');sys.exit(1)
press('z',0.12,0.55)   # enter ITEM (cursor starts on ITEM row)
for _ in range(4):press('down',0.09,0.22)
drv.shot('runs/devin_swe1/ht6_row.png')
press('z',0.12,0.55)   # select cinnamon bun
drv.shot('runs/devin_swe1/ht6_sel.png')
press('z',0.12,0.9)    # USE
time.sleep(0.4)
drv.shot('runs/devin_swe1/ht6_used.png')
log('post items',drv.st().get('items_csv'),'hp',drv.st().get('hp'))
for _ in range(4):press('x',0.1,0.22)
log('final items',drv.st().get('items_csv'),'hp',drv.st().get('hp'),'pos',drv.pos())
