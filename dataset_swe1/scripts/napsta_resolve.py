import sys,time
sys.path.insert(0,'runs/devin_swe1')
from stepper import *
from battlectl import goto_main,dodge_once,in_main_menu,in_bullet_box,parse_bullets

env,obs=connect()
def st():return obs['state']
def ss(label):save(obs,label);print(label,'hp',st().get('hp'),'xy',st().get('soul_x'),st().get('soul_y'),'blt',len(parse_bullets(st())),'msg',repr(st().get('msg','').split('|||')[0][:100]),flush=True)
def cheer():
 global obs
 # main -> ACT -> enemy -> Cheer at bottom-right
 obs,ok=goto_main(env,obs,1)
 print('gotoact',ok,st().get('soul_x'),st().get('soul_y'),flush=True)
 obs,*_=step(env,{'z':True},4);obs,*_=step(env,{},8)
 obs,*_=step(env,{'z':True},4);obs,*_=step(env,{},8)
 # navigate from check to cheer; if already there these taps harmlessly press walls
 obs,*_=step(env,{'right':True},2)
 obs,*_=step(env,{'down':True},2)
 print('actpos',st().get('soul_x'),st().get('soul_y'),flush=True)
 obs,*_=step(env,{'z':True},4);obs,*_=step(env,{},15)

def spare_if_yellow():
 global obs
 obs,ok=goto_main(env,obs,3)
 obs,*_=step(env,{'z':True},4);obs,*_=step(env,{},8)
 head=str(st().get('msg','')).split('|||')[0]
 print('mercyhead',repr(head),flush=True)
 # In these dumps yellow is encoded by \Y before the monster name or Spare. If uncertain, back out.
 yellow='\Y' in head
 if yellow:
  obs,*_=step(env,{'z':True},4);obs,*_=step(env,{},20)
  return True
 obs,*_=step(env,{'x':True},3);obs,*_=step(env,{},8)
 return False

def wait_transition():
 global obs
 # advance enemy/narration text until bullets or menu; z only occasionally
 for j in range(30):
  if parse_bullets(st()) or in_bullet_box(st()) or in_main_menu(st()) or not st().get('in_battle'):return
  obs,*_=step(env,{'z':True} if j%3==2 else {},3 if j%3==2 else 18)

def dodge_phase():
 global obs
 prev=[]
 for j in range(180):
  if not st().get('in_battle') or in_main_menu(st()):return
  if not (parse_bullets(st()) or in_bullet_box(st())):
   obs,*_=step(env,{},8)
   continue
  obs,prev,_=dodge_once(env,obs,prev)
  if j%10==0:print('dodge',j,'hp',st().get('hp'),'xy',st().get('soul_x'),st().get('soul_y'),'blt',len(parse_bullets(st())),flush=True)

for turn in range(1,7):
 print('TURN',turn,'start',st().get('hp'),st().get('soul_x'),st().get('soul_y'),flush=True)
 if not st().get('in_battle'):break
 if in_main_menu(st()):
  if spare_if_yellow():
   print('tried spare',st().get('in_battle'),flush=True)
   if not st().get('in_battle'):break
  if not st().get('in_battle'):break
  cheer()
  ss('aftercheer'+str(turn))
 wait_transition()
 dodge_phase()
 ss('endturn'+str(turn))
 if st().get('hp')<=6:
  print('LOW HP - aborting automation',flush=True);break
print('finalbattle?',st().get('in_battle'),'hp',st().get('hp'),'plot',st().get('plot'),'room',st().get('room_name'),flush=True)
print_state(st())
