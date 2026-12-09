import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,corenav,precise
from retrace_core import clear_dialogue,mv

def log(*a):print(*a,flush=True)
drv.attach();clear_dialogue('room_fire_core_freebattle')
pts=[(120,130),(160,130),(190,130),(190,90),(160,90),(120,90),(150,39),(150,20)]
for x,y in pts:
 if drv.st().get('room_name')!='room_fire_core_freebattle':break
 r1=mv('x',x,6);r2=mv('y',y,6)
 drv.tap('z',.15);time.sleep(.25)
 log('pt',x,y,r1,r2,drv.pos(),'plot',drv.st().get('plot'),'dlg',drv.st().get('dialogue'),'inter',drv.st().get('interact'),'hp',drv.st().get('hp'),'ib',drv.ib())
 if drv.st().get('dialogue') or drv.st().get('interact'):clear_dialogue('room_fire_core_freebattle',20)
# push north at several x after touching panels
for x in [150,120,190,90,210]:
 if drv.st().get('room_name')!='room_fire_core_freebattle':break
 mv('x',x,5);mv('y',39,5);precise.setdir(0,-1);time.sleep(1.2);precise.rel()
 log('northtry',x,drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'))
drv.shot('runs/devin_swe1/panelprobe_end.png')
log('end',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'kills',drv.st().get('kills'),'objs',drv.st().get('objs'))
