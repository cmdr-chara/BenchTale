import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv
import f6a_lib as F

def main():
    drv.attach();F.release();F.log('START',drv.pos())
    p=F.activate_right()
    if not p:F.log('no right');return 3
    # Continuous hard-right test: can the rightward input escape the return conveyor?
    F.hold({'right'},5.0,'hardright',shot=True)
    F.observe(2.0,'posthardright')
    drv.shot('runs/devin_swe1/f6a_hardright_end.png')
    F.log('FINAL',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'objs',drv.st().get('objs'))
    return 0
if __name__=='__main__':sys.exit(main())
