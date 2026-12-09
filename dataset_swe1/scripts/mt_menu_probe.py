import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
from PIL import Image
import numpy as np

def key(k,d):_focus_game();_os_key(k,d)
def tap(k,wait=.28):key(k,True);time.sleep(.08);key(k,False);time.sleep(wait)
def snap(name):
 obs=drv.env._obs(drv.st());Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+name)
def log(tag):
 s=drv.st(); print(tag,{k:s.get(k) for k in ['soul_x','soul_y','myfight','interact','dialogue','hp','blt','msg']},flush=True)

drv.attach();log('start');snap('mt_menu_start.png')
tap('x',.5);log('after_x');snap('mt_after_x.png')
# move right until act x193, then select
for i in range(5):
 s=drv.st();sx=s.get('soul_x');sy=s.get('soul_y')
 print('nav',i,sx,sy,flush=True)
 if sy==446 and sx==193:break
 if sy==446 and sx is not None and sx<193:tap('right',.25)
 elif sy==446 and sx is not None and sx>193:tap('left',.25)
 else:tap('x',.3)
tap('z',.65);log('after_act_select');snap('mt_act_menu.png')
print('done',flush=True)
