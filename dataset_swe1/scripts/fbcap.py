import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
drv.attach()
n=0
t0=time.time()
seen=False
while time.time()-t0<240:
    s=drv.st()
    r=s.get('room_name')
    if r=='room_fastbattle':
        n+=1
        try:drv.shot('runs/devin_swe1/fb_%03d.png'%n)
        except Exception:pass
        bl=s.get('blt') or []
        with open('runs/devin_swe1/fbtele.txt','a') as fh:
            fh.write('fb%d hp%s blt%s\n'%(n,s.get('hp'),bl[:12]))
        time.sleep(0.35)
    else:
        time.sleep(0.15)
print('done',n)
