import sys,time
sys.path.insert(0,'runs/devin_swe1')
import numpy as np,json
from xlib import X
import rawscan
x=X('runs/devin_swe1/xfscan.log')
log=x.log
log('start',x.pos(),x.room())
# player should be at (280,79) east island. retreat west along lane to snow, scanning.
# west slide from island - stops at F or passes?
for j in range(5):
    p=x.pos()
    if p[0]<55 or x.room()!='room_tundra_iceentrance':break
    x.step({'left':True},10)
    end,st=x.settle()
    log('west',j,p,'->',end,st)
log('at',x.pos())
x.step({},2)
scr=np.array(x.obs['screen'])
rep=rawscan.report(scr)
log('scan',json.dumps(rep))
x.save('xfsc')
log('done',x.pos())
