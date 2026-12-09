import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a):print(*a,flush=True)
s=drv.st()
log('start hp',s.get('hp'),'items',s.get('items_csv'))
if s.get('in_battle'):drv.flee()
# close any leftover menu
drv.tap('x',0.2);drv.tap('x',0.2)
drv.tap('c',0.6);time.sleep(0.4)
drv.tap('z',0.4);time.sleep(0.4)      # enter ITEM
for _ in range(4):
    drv.tap('down',0.12);time.sleep(0.18)  # to first Cinnamon Bun
drv.shot('runs/devin_swe1/ht2_row.png')
drv.tap('z',0.4);time.sleep(0.4)      # select item
drv.shot('runs/devin_swe1/ht2_sel.png')
drv.tap('z',0.5);time.sleep(0.8)      # USE
drv.shot('runs/devin_swe1/ht2_used.png')
log('post items',drv.st().get('items_csv'),'hp',drv.st().get('hp'))
for _ in range(4):
    drv.tap('x',0.25);time.sleep(0.2)
log('final items',drv.st().get('items_csv'),'hp',drv.st().get('hp'),'pos',drv.pos())
