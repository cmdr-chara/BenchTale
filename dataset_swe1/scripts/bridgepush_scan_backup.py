# undynebridge: east at full speed, CV-dodge fastbattle spear segments. Modelled on w8push.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,diag,dead

def main():
    drv.attach()
    log('bridgepush start',drv.pos(),'hp',drv.st().get('hp'))
    t0=time.time();bestx=0
    while time.time()-t0<420:
        s=drv.st()
        room=s.get('room_name')
        if dead():log('DIED');sys.exit(1)
        if room is None:
            if rlib.in_spearseg(s):rlib.spear_dodge();continue
            time.sleep(0.2);continue
        if room=='room_fastbattle' or rlib.in_spearseg(s):
            log('fastbattle cv-dodge @',drv.pos(),'hp',s.get('hp'))
            rlib.fastbattle_dodge_gap()
            continue
        if s.get('in_battle'):
            rlib.fleeif();continue
        if room!='room_water_undynebridge':
            log('ROOM CHANGED ->',room,drv.pos(),'plot',s.get('plot'))
            return 0
        if s.get('choicer'):
            log('CHOICER',drv.pos(),(s.get('msg') or '')[-150:])
            drv.tap('z',0.25);time.sleep(0.2);continue
        if s.get('dialogue'):
            drv.tap('z',0.25);time.sleep(0.15);continue
        # unconditional z-tap: monologue/interaction flags are unreliable in chase rooms.
        # z in open overworld is a no-op; near Undyne it may advance the script.
        drv.tap('z',0.05)
        # heal between volleys: items are plentiful, each volley gap is a few seconds.
        p0=drv.pos()
        if p0[0] is not None and p0[0]>650 and (s.get('hp') or 20)<=12:
            log('wall heal attempt hp',s.get('hp'))
            rlib.heal_if_needed(20)
        p=drv.pos()
        if p[0] is None:time.sleep(0.2);continue
        x,y=p
        if x>bestx+3:
            bestx=x;log('bridge east progress',p,'hp',s.get('hp'))
        # bridge ZIGZAGS: at x581 the upper planks end at a vertical column - must descend
        # south then continue east on the lower bridge. stall-driven vertical scan.
        keys=['right']
        if x>=725:
            # UNDYNE WALL at x743. wide lane scan: align to each candidate y, hard-push east,
            # if x fails to grow past 746 for 2.5s rotate to next lane.
            lanes=[228,236,220,212,244,184,176,168,196,204]
            st=getattr(main,'_scan',None)
            now=time.time()
            if st is None or st.get('lane') is None:
                st={'lane':0,'t0':now,'x0':x};main._scan=st
            lane=st['lane']%len(lanes);ty=lanes[lane]
            if abs(y-ty)>7:
                keys=['down'] if y<ty else ['up']
                st['t0']=now;st['x0']=x
            else:
                keys=['right']
                if x>746:
                    log('PAST UNDYNE at lane',ty,'x',x)
                if now-st['t0']>2.5 and x<=746:
                    log('lane',ty,'no pass (x%d) - next'%x)
                    st['lane']+=1;st['t0']=now;st['x0']=x
                    if st['lane']>=len(lanes)*2:
                        log('ALL LANES FAIL - wall is total - RETREAT TEST')
                        st['lane']=0
                        st['mode']='retreat';st['t0']=now
            if st.get('mode')=='retreat':
                keys=['left']
                if x<620 or now-st['t0']>4.0:
                    log('retreat done at x',x,'- re-approaching')
                    st['mode']=None;st['t0']=time.time()
                diag(keys,0.25)
                continue
        elif x>565:
            if y<190:
                keys=['right','down']
            elif y>205:
                keys=['right','up']
            else:
                keys=['right']
        else:
            if y<55:keys.append('down')
            elif y>215:keys.append('up')
        diag(keys,0.25)
    log('bridgepush end',drv.pos())
    return 0
