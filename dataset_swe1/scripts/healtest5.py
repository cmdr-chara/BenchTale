import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key,_focus_game
drv.attach()
def log(*a):print(*a,flush=True)
def press(k,hold=0.12,post=0.3):
    _focus_game()
    time.sleep(0.04)
    _os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(post)
# gameover recovery
for i in range(40):
    if drv.st().get('room_name')!='room_gameover':break
    press('z',0.12,0.6)
log('post-reload',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
time.sleep(1)
# test immediately, no walking
def menu_open():
    p1=drv.pos()
    press('down',0.08,0.3)
    return drv.pos()==p1
opened=False
for attempt in range(5):
    press('c',0.15,0.5)
    if menu_open():opened=True;log('menu open attempt',attempt+1);break
    log('not open',attempt+1,'pos',drv.pos())
if not opened:sys.exit(1)
press('z',0.12,0.5)
for _ in range(4):press('down',0.08,0.22)
drv.shot('runs/devin_swe1/ht5_row.png')
press('z',0.12,0.5)
drv.shot('runs/devin_swe1/ht5_sel.png')
press('z',0.12,0.9)
time.sleep(0.4)
drv.shot('runs/devin_swe1/ht5_used.png')
log('post items',drv.st().get('items_csv'),'hp',drv.st().get('hp'))
for _ in range(4):press('x',0.1,0.2)
log('final items',drv.st().get('items_csv'),'hp',drv.st().get('hp'),'pos',drv.pos())
