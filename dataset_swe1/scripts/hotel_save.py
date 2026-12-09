import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
from PIL import Image
import numpy as np

def key(k,d):_focus_game();_os_key(k,d)
def rel():
 for k in ('left','right','up','down'):key(k,False)
def tap(k,wait=.32):key(k,True);time.sleep(.08);key(k,False);time.sleep(wait)
def snap(n):
 obs=drv.env._obs(drv.st());Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+n)
drv.attach();print('start',drv.pos(),flush=True)
# move up until near sparkle y435, face up into it, then z
rel();key('up',True);t0=time.time()
while time.time()-t0<5:
 x,y=drv.pos()
 if y is not None and y<=435:break
 time.sleep(.04)
rel();time.sleep(.15);key('up',True);time.sleep(.08);key('up',False);time.sleep(.15)
print('prez',drv.pos(),flush=True);snap('hotel_save_pre.png')
tap('z',.7);snap('hotel_save_menu.png');print('menu?',{k:drv.st().get(k) for k in ['interact','dialogue','choicer','choice','mv','msg']},flush=True)
# try z on current selection; screenshot after each, max 4, then leave keys released
for i in range(4):
 tap('z',.65)
 s=drv.st();print('z',i,{k:s.get(k) for k in ['px','py','mv','interact','dialogue','choicer','choice','hp','plot']},repr((s.get('msg') or '')[-90:]),flush=True)
 snap(f'hotel_save_z{i}.png')
 if s.get('mv')==1 and not s.get('dialogue') and not s.get('interact'):break
print('end',drv.pos(),drv.st().get('hp'),drv.st().get('plot'),drv.st().get('kills'),flush=True)
