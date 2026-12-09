import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'runs/devin_swe1')
import drv,precise,corenav

def brief():
 s=drv.st();return {'room':s.get('room_name'),'pos':drv.pos(),'hp':s.get('hp'),'plot':s.get('plot'),'kills':s.get('kills'),'interact':s.get('interact'),'dlg':s.get('dialogue'),'objs':s.get('objs')}

drv.attach();precise.rel();precise.focus()
print('start',brief(),flush=True)
# The final CORE corridor is a straight eastward walk. corenav z-advances
# Alphys's mandatory dialogue interruptions while preserving input control.
for target in [260,420,650,900,1080,1240]:
 r=corenav.move_x(target,timeout=18)
 print('mvx',target,r,brief(),flush=True)
 if r is not True and r!='timeout' and r!='stuck':break
 time.sleep(.15)
# At far east, interact/open elevator if present and continue z advancement.
for i in range(20):
 s=drv.st()
 print('tail',i,brief(),flush=True)
 if s.get('room_name') not in ('room_fire_core_final',):break
 drv.tap('z',.12)
 if not (s.get('interact') or s.get('dialogue')):
  corenav.move_x(1300,timeout=3)
 time.sleep(.2)
print('final',brief(),flush=True)
precise.rel()
