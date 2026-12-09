import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv
drv.attach()
def log(*a):print(*a,flush=True)
s=drv.st()
log('start',s.get('room_name'),drv.pos(),'hp',s.get('hp'),'items',s.get('items_csv'))
if s.get('in_battle'):
    log('in battle - cant test cleanly, fleeing');drv.flee()
# step 1: open menu with c
drv.tap('c',0.5);time.sleep(0.5)
drv.shot('runs/devin_swe1/ht_menu.png')
log('after c - dialogue?',drv.st().get('dialogue'))
# step 2: z to enter ITEM
drv.tap('z',0.4);time.sleep(0.5)
drv.shot('runs/devin_swe1/ht_itemsub.png')
# step 3: up-wrap + z select + z use
drv.tap('up',0.15);time.sleep(0.3)
drv.shot('runs/devin_swe1/ht_itemrow.png')
drv.tap('z',0.4);time.sleep(0.5)
drv.shot('runs/devin_swe1/ht_useopt.png')
drv.tap('z',0.5);time.sleep(0.6)
drv.shot('runs/devin_swe1/ht_afteruse.png')
log('post items',drv.st().get('items_csv'),'hp',drv.st().get('hp'))
for _ in range(4):
    drv.tap('x',0.3);time.sleep(0.25)
drv.shot('runs/devin_swe1/ht_closed.png')
log('final hp',drv.st().get('hp'),'items',drv.st().get('items_csv'),'pos',drv.pos())
