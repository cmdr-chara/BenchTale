import sys,time
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import madjick
from PIL import Image
import numpy as np,drv
mb=madjick.MadjickBattle()
s=mb.st();print('start',{k:s.get(k) for k in ['soul_x','soul_y','hp','myfight','in_battle','frame']},flush=True)
# if still in ACT options, choose Sing (down from Check)
if s.get('soul_x')==64 and s.get('soul_y')==278:
    mb.tap('down',2,4)
    print('after down',mb.st().get('soul_x'),mb.st().get('soul_y'),flush=True)
    mb.tap('z',2,6)
# advance until wave or 30 frames beyond current; end paused for safe inspection
f0=mb.st().get('frame') or 0
while (mb.st().get('frame') or 0)-f0<35:
    s=mb.st()
    if mb.in_wave(s) and s.get('myfight') in (0,'0',None):break
    if s.get('soul_x') in (-400,-200) or s.get('myfight') in (2,'2'):mb.tap('z',2,4)
    else:mb.empty(4)
s=mb.st();print('endpaused',{k:s.get(k) for k in ['soul_x','soul_y','hp','myfight','in_battle','frame']},flush=True)
drv.attach();sc=drv.env._obs(s).get('screen')
if sc is not None:Image.fromarray(np.ascontiguousarray(sc)).convert('RGB').save('runs/devin_swe1/knight_probe.png')
# INTENTIONALLY leave process suspended for zero-risk inspection; next controller rebalances suspend count.
