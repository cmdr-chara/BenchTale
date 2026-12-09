import sys,time,os
sys.path.insert(0,'runs/devin_swe1')
import drv
import f6a_lib as F

def main():
    mode=sys.argv[1] if len(sys.argv)>1 else 'rd'
    keys={'r':{'right'},'rd':{'right','down'},'ru':{'right','up'},'d':{'down'},'u':{'up'}}[mode]
    drv.attach();F.release();F.log('START',drv.pos(),'mode',mode)
    # If on the lower return belt, let it carry home first.
    p=drv.pos()
    if p[1] and p[1]>140 and p[0] and p[0]<530:
        F.log('waiting passive center from',p);F.observe(5,'precenter')
    p=F.activate_right()
    if not p:F.log('no right');return 3
    F.hold(keys,5.0,'combo',shot=True)
    F.observe(2.0,'postcombo')
    drv.shot('runs/devin_swe1/f6a_combo_%s_end.png'%mode)
    F.log('FINAL',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'objs',drv.st().get('objs'))
    return 0
if __name__=='__main__':sys.exit(main())
