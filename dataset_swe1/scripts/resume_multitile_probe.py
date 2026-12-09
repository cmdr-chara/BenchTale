import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
from PIL import Image
import numpy as np

def key(k,d): _focus_game(); _os_key(k,d)
def tapz():
    key('z',True); time.sleep(.09); key('z',False); time.sleep(.22)
def snap(name):
    try:
        obs=drv.env._obs(drv.st())
        Image.fromarray(np.ascontiguousarray(obs['screen'])).convert('RGB').resize((1280,960),Image.NEAREST).save('runs/devin_swe1/'+name)
    except Exception as e: print('snap err',e,flush=True)

drv.attach()
print('start',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'),'mv',drv.st().get('mv'),'intr',drv.st().get('interact'),'dlg',drv.st().get('dialogue'),flush=True)
snap('mt_start.png')
last=None;t0=time.time();lz=0
while time.time()-t0<55:
    s=drv.st(); now=time.time()
    tup=(s.get('room_name'),s.get('px'),s.get('py'),s.get('mv'),s.get('interact'),s.get('dialogue'),s.get('in_battle'),s.get('battlegroup'),s.get('hp'),s.get('plot'))
    if tup!=last:
        print('state',tup,flush=True);last=tup
    if s.get('in_battle'):
        print('BATTLE_DETECTED',s.get('battlegroup'),s.get('monsterhp'),flush=True);snap('mt_battle.png');break
    if s.get('mv')==1 and not s.get('dialogue') and not s.get('interact'):
        print('CONTROL_RESTORED',flush=True);snap('mt_control.png');break
    if now-lz>.42:
        tapz();lz=now
    time.sleep(.08)
print('end',drv.st().get('room_name'),drv.pos(),drv.st().get('hp'),drv.st().get('plot'),drv.st().get('kills'),'battle',drv.st().get('in_battle'),'mv',drv.st().get('mv'),'dlg',drv.st().get('dialogue'),flush=True)
