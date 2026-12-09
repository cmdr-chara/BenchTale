import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
import drv,nav
drv.attach()
def log(*a):print(*a,flush=True)
t0=time.time()
cur_room=None;lastx=None;progtime=time.time();probe_offset=0
shotn=0
while time.time()-t0<480:
    s=drv.st()
    room=s.get('room_name')
    if room!=cur_room:
        cur_room=room;lastx=None;progtime=time.time();probe_offset=0
        shotn+=1
        try:drv.shot('runs/devin_swe1/me_room%d.png'%shotn)
        except Exception:pass
        log('ROOM',room,drv.pos(),'objs',s.get('objs'),'plot',s.get('plot'))
        time.sleep(0.5);continue
    if s.get('in_battle'):
        log('battle - fleeing @',drv.pos());drv.flee();continue
    if s.get('choicer'):
        log('CHOICER ACTIVE - halting for decision @',drv.pos(),'msg:',(s.get('msg') or '')[-200:])
        drv.shot('runs/devin_swe1/me_choicer.png');break
    if s.get('dialogue'):
        drv.tap('z',0.35);continue
    p=drv.pos()
    if p[0] is None:time.sleep(0.2);continue
    x,y=p
    if lastx is None or x>lastx+2:
        lastx=x;progtime=time.time();probe_offset=0
    stuck=time.time()-progtime>1.6
    if not stuck:
        nav.diag(['right'],0.3)
    else:
        probe_offset+=1
        dy=[(20,1),(20,-1),(50,1),(50,-1),(90,1),(90,-1),(140,1),(140,-1)][min(probe_offset-1,7)]
        log('stuck x%d y%d detour %s'%(x,y,dy))
        key='down' if dy[1]>0 else 'up'
        for _ in range(int(dy[0]/6)):
            nav.diag(['right',key],0.25)
            p2=drv.pos()
            if p2[0] and p2[0]>x+2:break
        progtime=time.time()
        if probe_offset>8:
            log('exhausted detours at',drv.pos(),'- halting')
            drv.shot('runs/devin_swe1/me_stuck.png');break
log('done. final',cur_room,drv.pos())
s=drv.st();log('final objs',s.get('objs'),'plot',s.get('plot'),'hp',s.get('hp'))
