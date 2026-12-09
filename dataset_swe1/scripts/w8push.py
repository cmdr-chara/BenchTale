import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,heal_if_needed,fleeif,dead
drv.attach()
t0=time.time()
cur_room=None;lastx=None;progtime=time.time();scanstage=0
shotn=0
lasthealtry=0
lasthp=None
while time.time()-t0<560:
    s=drv.st()
    room=s.get('room_name')
    if dead():log('DIED');sys.exit(1)
    if room is None:
        if rlib.in_spearseg(s):
            rlib.spear_dodge();continue
        time.sleep(0.25);continue
    if room=='room_fastbattle' or rlib.in_spearseg(s):
        # Undyne spear microbattle: CV-dodge the visible red soul. Do not flee
        # and do not hold overworld movement keys while the bullet board is up.
        log('fastbattle/spear cv-dodge @',drv.pos(),'hp',s.get('hp'))
        rlib.fastbattle_dodge_cv()
        continue
    if s.get('in_battle'):
        rlib.fleeif();continue
    if room!='room_water8':
        log('ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'))
        break
    if s.get('in_battle'):
        rlib.fleeif();continue
    hpnow=s.get('hp')
    if hpnow is not None and lasthp is not None and hpnow<lasthp:
        try:
            drv.shot('runs/devin_swe1/hpdrop_%d_%d.png'%(hpnow,int(time.time())))
            import json as _j
            _j.dump(s,open('runs/devin_swe1/hpdrop_state.json','w'))
            log('HPDROP %d->%d at'%(lasthp,hpnow),drv.pos(),'room',room,'battle',s.get('in_battle'),'soul',s.get('soul_x'),s.get('soul_y'),'blt',len(s.get('blt') or []))
        except Exception as e:log('shot fail',e)
    if hpnow is not None:lasthp=hpnow
    # Menu is disabled during the Undyne chase (verified healfail.png); do not waste time healing.
    if s.get('choicer'):
        log('CHOICER - halting for operator',drv.pos(),(s.get('msg') or '')[-150:])
        drv.shot('runs/devin_swe1/w8_choicer.png');sys.exit(2)
    if s.get('dialogue'):
        drv.tap('z',0.3);time.sleep(0.2);continue
    if rlib.in_spearseg(s):
        log('spear segment - dodging, hp',s.get('hp'))
        rlib.spear_dodge()
        continue
    p=drv.pos()
    if p[0] is None:time.sleep(0.2);continue
    x,y=p
    if lastx is None or x>lastx+2:
        if lastx is not None and x-lastx>100:
            pass
        lastx=x;progtime=time.time();scanstage=0
    if time.time()-progtime<0.55:
        # speed is survival. Stay in the measured pier lane, but do not wobble
        # unless drifting off it; at the T junction climb high enough (y<=128)
        # before committing east onto the upper pier.
        if x<1125:
            keys=['right']
            if y<178:keys.append('down')
            elif y>202:keys.append('up')
        elif x<1210 and y>128:
            keys=['up']
            if x<1144:keys.append('right')
        else:
            # Past the vertical junction, commit east even if the x1278 bypass
            # has dropped us to the lower pier (y180+). The old y-only test
            # pulled us back north and turned every support post into a stall.
            keys=['right']
            if x<1210:
                if y<120:keys.append('down')
                elif y>136:keys.append('up')
            else:
                # The far-east pier is a descending staircase toward doorA
                # (door trigger y200-220). Bias progressively lower instead of
                # clinging to the high edge and wasting time in scan loops.
                if x>1700:
                    if y<192:keys.append('down')
                    elif y>218:keys.append('up')
                else:
                    if y<172:keys.append('down')
                    elif y>205:keys.append('up')
        diag(keys,0.18)
        continue
    # stuck: vertical scan protocol - deeper each stage
    scanstage+=1
    log('stuck x%d y%d scanstage%d'%(x,y,scanstage))
    if scanstage>10:
        log('SCAN EXHAUSTED at',drv.pos())
        drv.shot('runs/devin_swe1/w8_scanend.png');sys.exit(3)
    # alternate probing south-first (lower pier visible in screenshot) then north, increasing depth
    depth=35+scanstage*35
    if x>1200:
        direction=1 if scanstage%2==1 else -1  # east bypass/staircase: drop first
    elif x>1000:
        direction=-1 if scanstage%2==1 else 1  # junction: up first
    else:
        direction=1 if scanstage%2==1 else -1
    key='down' if direction>0 else 'up'
    starty=y
    moved=0
    tscan=time.time()
    while time.time()-tscan<2.2 and abs((drv.pos()[1] or y)-starty)<depth:
        if dead():sys.exit(1)
        if drv.ib():drv.flee();continue
        diag(['right',key],0.18)
        p2=drv.pos()
        if p2[0] and p2[0]>x+3:
            log('unblocked at',p2);break
    progtime=time.time()
    # after scan, recentre x-progress timer but keep lastx so it genuinely must advance
log('final',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
