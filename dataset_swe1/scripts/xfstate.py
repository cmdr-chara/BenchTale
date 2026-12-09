"""retreat west to snow, scan full field - is F red?"""
import sys,time
sys.path.insert(0,'runs/devin_swe1')
import numpy as np,json
from xlib import X
import sys as _s;_s.path.insert(0,'runs/devin_swe1')
import rawscan
x=X('xfstate.log')
log=x.log
log('start',x.pos(),x.room())
for j in range(5):
    p=x.pos()
    if p[0]<55 or x.room()!='room_tundra_iceentrance':break
    x.step({'left':True},10)
    end,st=x.settle()
    log('west',j,p,'->',end,st)
log('at',x.pos(),x.room())
x.step({},2)
scr=np.array(x.obs['screen'])
rep=rawscan.report(scr)
log('scan',json.dumps(rep))
x.save('xfs_scan')
log('done',x.pos())
