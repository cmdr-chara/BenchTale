import sys,time,subprocess,os,json
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
# controlled technical restart of a corrupted plot0 boot; observe natural boot without input
subprocess.run(['taskkill','/PID','4364','/F'],capture_output=True)
time.sleep(2)
gd=r'C:/Program Files (x86)/Steam/steamapps/common/Undertale'
subprocess.Popen([gd+'/UNDERTALE.exe','-game','data_bench.win'],cwd=gd,creationflags=subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.DETACHED_PROCESS)
print('launched',flush=True)
time.sleep(4)
import drv
# attach but do not input
drv.attach()
print('attached',flush=True)
t0=time.time();last=None
for i in range(80):
    s=drv.st(); key=(s.get('room_name'),s.get('plot'),s.get('px'),s.get('py'),s.get('dialogue'),s.get('interact'))
    if key!=last or i%10==0:
        print(round(time.time()-t0,1),key,'frame',s.get('frame'),flush=True)
        try:drv.shot('runs/devin_swe1/bootobs_%02d.png'%i)
        except Exception as e: print('shoterr',e,flush=True)
        last=key
    time.sleep(0.5)
print('final',drv.st().get('room_name'),drv.pos(),drv.st().get('plot'),flush=True)
