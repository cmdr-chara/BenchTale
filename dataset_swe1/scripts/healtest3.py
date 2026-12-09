import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
from undertale_bench.ipc import _os_key
drv.attach()
def log(*a):print(*a,flush=True)
def press(k,hold=0.18,post=0.25):
    _os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(post)
s=drv.st()
log('start hp',s.get('hp'),'pos',drv.pos())
if s.get('in_battle'):drv.flee()
# open menu with verification: menu open = player frozen when pressing arrows.
def menu_open():
    p1=drv.pos()
    press('down',0.1,0.3)
    p2=drv.pos()
    # in menu: arrows move cursor not player; in field: player moves down
    return p1==p2
opened=False
for attempt in range(4):
    press('c',0.2,0.45)
    if menu_open():
        opened=True;log('menu open on attempt',attempt+1);break
    log('menu not open attempt',attempt+1)
if not opened:
    log('FAIL open');sys.exit(1)
press('z',0.15,0.4)  # enter ITEM
# navigate down x4 to cinnamon bun - use presses with verification-free timing
for _ in range(4):
    press('down',0.12,0.22)
drv.shot('runs/devin_swe1/ht3_row.png')
press('z',0.15,0.45)  # select
drv.shot('runs/devin_swe1/ht3_sel.png')
press('z',0.15,0.7)   # USE
time.sleep(0.5)
drv.shot('runs/devin_swe1/ht3_used.png')
log('post items',drv.st().get('items_csv'),'hp',drv.st().get('hp'))
for _ in range(4):
    press('x',0.12,0.25)
log('final items',drv.st().get('items_csv'),'hp',drv.st().get('hp'),'pos',drv.pos())
