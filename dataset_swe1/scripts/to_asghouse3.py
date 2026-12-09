import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv,precise,storymove as sm

def flags():
 s=sm.st();f=(s.get('flags_csv') or '').split(',');return tuple(f[i] for i in [450,452,453,455,456])
sm.drv.attach();sm.precise.rel();print('start',sm.brief(),flags(),flush=True)
# kitchen -> asghouse2 through south door
sm.move_y(216,12);sm.push(0,1,4,room='room_kitchen_final');print('to2',sm.brief(),flags(),flush=True)
# asghouse2 -> east exit, then asghouse1 -> east doorC into asghouse3
if sm.st().get('room_name')=='room_asghouse2':
 sm.move_y(165,10);sm.move_x(292,20);sm.push(1,0,4,room='room_asghouse2');print('to1',sm.brief(),flags(),flush=True)
if sm.st().get('room_name')=='room_asghouse1':
 sm.move_y(198,10);sm.move_x(290,20);sm.move_y(170,10);sm.push(1,0,4,room='room_asghouse1');print('to3',sm.brief(),flags(),flush=True)
# asghouse3: cross far east then return west for the paired story scenes
if sm.st().get('room_name')=='room_asghouse3':
 print('east_story',sm.move_x(470,100),sm.brief(),flags(),flush=True)
 print('west_story',sm.move_x(90,100),sm.brief(),flags(),flush=True)
print('final',sm.brief(),flags(),sm.st().get('objs'),flush=True)
