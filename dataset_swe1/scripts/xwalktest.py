"""player at (160,97) on F - walk south off it, scan F state"""
import sys,time
sys.path.insert(0,'.')
sys.path.insert(0,'../../env')
import numpy as np
from xlib import X
import rawscan
x=X('xwalktest.log')
log=x.log
log('start',x.pos(),x.room())
if x.room()!='room_tundra_iceentrance':
    log('wrong room abort');raise SystemExit
# walk south back onto H
for i in range(8):
    x.step({'down':True},3)
    x.step({},2)
    p=x.pos()
    log('s',i,p)
    if p[1]>=103:break
# scan raw
x.step({},2)
scr=np.array(x.obs['screen'])
import json
rep=rawscan.report(scr)
log('scan',json.dumps(rep))
x.save('xwt_scan')
# decode F position (319,219)
fred=[c for c in rep['red'] if abs(c[0]-319)<15 and abs(c[1]-219)<15]
fblue=[c for c in rep['blue'] if abs(c[0]-319)<15 and abs(c[1]-219)<15]
log('F red clusters',fred,'blue clusters',fblue)
log('done',x.pos())
