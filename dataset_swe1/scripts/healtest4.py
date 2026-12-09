import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key,_focus_game
drv.attach()
def log(*a):print(*a,flush=True)
def press(k,hold=0.12,post=0.25):
    _focus_game()
    time.sleep(0.04)
    _os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(post)
s=drv.st()
log('start hp',s.get('hp'),'pos',drv.pos())
if s.get('in_battle'):drv.flee()
def menu_open():
    p1=drv.pos()
    press('down',0.08,0.3)
    return drv.pos()==p1
opened=False
for attempt in range(5):
    press('c',0.15,0.5)
    if menu_open():opened=True;log('menu open attempt',attempt+1);break
    log('not open',attempt+1)
if opened:
    press('z',0.12,0.45)
    for _ in range(4):press('down',0.08,0.2)
    drv.shot('runs/devin_swe1/ht4_row.png')
    press('z',0.12,0.45)
    drv.shot('runs/devin_swe1/ht4_sel.png')
    press('z',0.12,0.8)
    time.sleep(0.4)
    drv.shot('runs/devin_swe1/ht4_used.png')
    log('post items',drv.st().get('items_csv'),'hp',drv.st().get('hp'))
    for _ in range(4):press('x',0.1,0.2)
    log('final items',drv.st().get('items_csv'),'hp',drv.st().get('hp'),'pos',drv.pos())
