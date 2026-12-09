import sys,time,json,os
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from taschase import KEYS
drv.attach()
outdir='runs/devin_swe1/quizprobe'
os.makedirs(outdir,exist_ok=True)
def keyset(**kw):
 d={k:False for k in KEYS};d.update(kw);drv.env.ipc.send_keys(d)
def tap(k,h=.07,w=.12):
 keyset(**{k:True});time.sleep(h);keyset();time.sleep(w)
def logline(x):
 with open(outdir+'/log.jsonl','a') as f:f.write(json.dumps(x)+'\n')
open(outdir+'/log.jsonl','w').close()
# Current position is ACT monster-select. Select Cry: Mettaton, right to Cry, confirm.
tap('z');time.sleep(.25);tap('right');time.sleep(.12);tap('z');time.sleep(.8)
# Advance resulting action/enemy text briskly, but stop before the question timer can fully expire.
for i in range(8):
 tap('z');time.sleep(.22)
 s=drv.st();logline({'t':time.time(),'phase':'advance','i':i,'state':{k:s.get(k) for k in ['frame','hp','soul_x','soul_y','in_battle','room_name','dialogue','interact']}})
# Capture the quiz phase at high cadence without input.
t0=time.time();n=0;lastshot=0
while time.time()-t0<24:
 s=drv.st()
 if time.time()-lastshot>.32:
  p='%s/q%03d.png'%(outdir,n);drv.shot(p);n+=1;lastshot=time.time()
 logline({'t':time.time(),'phase':'watch','state':{k:s.get(k) for k in ['frame','hp','soul_x','soul_y','in_battle','room_name','dialogue','interact']},'blt':len(s.get('blt') or [])})
 if s.get('room_name')=='room_gameover' or not s.get('in_battle'):break
 time.sleep(.06)
keyset()
print('done',drv.st().get('room_name'),{k:drv.st().get(k) for k in ['hp','soul_x','soul_y','in_battle','plot','kills']},'shots',n)
