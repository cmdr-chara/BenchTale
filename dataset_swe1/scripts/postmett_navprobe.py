import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'runs/devin_swe1')
import drv,precise,corenav

def stbrief():
 s=drv.st();return (s.get('room_name'),drv.pos(),s.get('hp'),s.get('plot'),s.get('kills'),s.get('interact'),s.get('dialogue'))
def mvx(x,t=5):
 r=corenav.move_x(x,timeout=t);print('mvx',x,r,stbrief(),flush=True);return r
def mvy(y,t=5):
 r=corenav.move_y(y,timeout=t);print('mvy',y,r,stbrief(),flush=True);return r

drv.attach();precise.rel();precise.focus()
print('start',stbrief(),flush=True)
# Skirt the central wreck/NPC cluster, then re-enter the narrow north corridor.
for x,y in [(110,0),(0,650),(150,0),(0,620),(150,0),(0,500),(0,300),(0,80)]:
 if x:mvx(x,5)
 if y:mvy(y,7)
 if drv.st().get('room_name')!='room_fire_core_metttest':break
# If a north door needs confirmation/interaction, try z while continuing north.
for i in range(8):
 if drv.st().get('room_name')!='room_fire_core_metttest':break
 drv.tap('z',.12);mvy(20,3)
print('final',stbrief(),flush=True)
precise.rel()
