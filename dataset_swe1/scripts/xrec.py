"""recovery + snow strip calibration"""
import sys
sys.path.insert(0,'runs/devin_swe1')
from xlib import X
x=X('runs/devin_swe1/xrec.log')
log=x.log
log('start room',x.room(),x.pos())
if x.room()=='room_tundra_icehole':
    x.restore()
log('post-restore',x.room(),x.pos())
x.save('xrec_0')
# scan baseline - should be pristine
if x.room()=='room_tundra_iceentrance':
    s,named=x.scan('baseline')
    # measure the snow strip: where exactly - walk west first to ensure on snow
    # careful: if on ice mid-field, moving is dangerous. log position context
    log('now measuring. pos',x.pos())
    # test: tiny west press - what happens
    p0=x.pos()
    x.step({'left':True},4)
    x.step({},3)
    log('west tap',p0,'->',x.pos())
    x.step({},5)
    log('settled',x.pos())
    # south walk measurement on snow
    if x.pos()[0]<40:
        ys=[]
        for i in range(50):
            x.step({'down':True,'left':True},3)
            x.step({},2)
            p=x.pos()
            ys.append(p)
            if x.room()!='room_tundra_iceentrance':
                log('LEFT at',p,x.room())
                break
            if len(ys)>4 and ys[-1]==ys[-2]==ys[-3]:
                log('stuck at',p)
                break
        log('south track',ys)
    x.save('xrec_1')
log('done',x.room(),x.pos())
