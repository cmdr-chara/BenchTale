import sys
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import madjick,drv
from undertale_bench.keys import NO_KEYS
from PIL import Image
import numpy as np
mb=madjick.MadjickBattle()
f0=mb.st().get('frame') or 0
# advance exactly 24 frames empty in controlled chunks, then pause
while (mb.st().get('frame') or 0)-f0<24:
    mb.empty(3)
s=mb.st();print('paused probe',{k:s.get(k) for k in ['soul_x','soul_y','hp','myfight','in_battle','frame']},flush=True)
try:mb.env.ipc.send_keys(dict(NO_KEYS))
except Exception:pass
drv.attach();sc=drv.env._obs(s).get('screen')
if sc is not None:Image.fromarray(np.ascontiguousarray(sc)).convert('RGB').save('runs/devin_swe1/knight_probe.png')
# intentionally remain suspended
