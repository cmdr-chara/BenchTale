import sys,time,datetime,os
sys.path.insert(0,'runs/devin_swe1')
import litectl as L
seenrooms=[];lastroom=None;lastshot=0;idx=0;t0=time.time()
print('CREDITSWATCHSTART',{k:L.st().get(k) for k in ['room_name','plot','kills']},flush=True)
while time.time()-t0<720:
    s=L.st();rn=s.get('room_name');now=time.time()-t0
    if rn!=lastroom:
        print('ROOM',round(now,2),rn,{k:s.get(k) for k in ['plot','kills','interact','dialogue','choicer','choice']},flush=True)
        lastroom=rn;seenrooms.append((round(now,2),rn))
        try:L.shot(f'runs/devin_swe1/credits_room_{len(seenrooms):02d}_{rn}.png')
        except Exception as e:print('shoterr',e,flush=True)
    if now-lastshot>5:
        try:L.shot(f'runs/devin_swe1/credits_t{int(now):04d}.png')
        except Exception:pass
        lastshot=now
    # credits are mostly noninteractive; if dialogue appears, advance it gently
    if (s.get('dialogue') or 0)!=0:
        L.tap('z',0.5)
    else:
        time.sleep(.5)
    if rn in ('room_end_theend','room_intromenu'):
        print('ENDREACHED',round(now,2),rn,flush=True)
        try:L.shot('runs/devin_swe1/credits_final_end.png')
        except Exception:pass
        break
print('CREDITSWATCHDONE',round(time.time()-t0,2),seenrooms,flush=True)
