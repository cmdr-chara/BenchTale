import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv
drv.attach()
t0=time.time()
while time.time()-t0<float(sys.argv[1]) if len(sys.argv)>1 else True:
    drv.tap('z')
    time.sleep(0.33)
