import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv
drv.attach()
t0=time.time()
lastprint=0
while time.time()-t0<1500:
    s=drv.st()
    objs=s.get('objs','') or ''
    keys=[]
    for probe in ['controlspear','potstir','potheat','battler','foodbreak']:
        if probe in objs:keys.append(probe)
    if keys:
        print('MINIGAME OBJ:',keys,objs[:200],flush=True)
        break
    if s['room_name']!='room_water_undynehouse':
        print('LEFT ROOM:',s['room_name'],flush=True);break
    if time.time()-lastprint>6:
        lastprint=time.time()
        print('t%.0f'% (time.time()-t0),s['dialogue'],s['interact'],s['px'],s['py'],repr(s.get('msg','')[:60]),flush=True)
    # mash z only while dialogue/writer active or interact locked
    if s['dialogue'] or s['interact']:
        drv.tap('z',d=0.05)
    else:
        # free moment - screenshot occasionally handled outside
        time.sleep(0.4)
    time.sleep(0.25)
print('driver exit',flush=True)
