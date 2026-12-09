# generic forward explorer: march east (or toward doorA objs) with healing, logging, screenshots.
import sys,time
sys.path.insert(0,'env'); sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from rlib import log,nav,diag,heal_if_needed,fleeif,dead
drv.attach()
if drv.st().get('room_name')=='room_water_undynebridge':
    import bridgepush
    sys.exit(bridgepush.main())
if drv.st().get('room_name')=='room_water_preundyne':
    import pu
    sys.exit(pu.main())
if drv.st().get('room_name')=='room_water_waterfall4':
    import wf4
    sys.exit(wf4.main())
if drv.st().get('room_name')=='room_water_waterfall2':
    import wf2
    sys.exit(wf2.main())
if drv.st().get('room_name')=='room_water_onionsan':
    import osan
    sys.exit(osan.main())
if drv.st().get('room_name')=='room_water12':
    import w12run
    sys.exit(w12run.main())
if drv.st().get('room_name') in ('room_water11','room_water_bird'):
    import water11x
    sys.exit(water11x.main())
# Outside the scripted Undyne chase the normal menu works again: top up with
# the free reload-restored food before exploring dangerous new rooms.
try:
    _s0=drv.st()
    if _s0.get('room_name') not in ('room_water7','room_water8') and (_s0.get('hp') or 20)<=12 and any(str(i) in (_s0.get('items_csv') or '').split(',') for i in (19,20,21)):
        import heal
        heal.eat_healitem(logf=log)
except Exception as _e:log('startup heal error',repr(_e))
t0=time.time()
lasthealtry=0;cur_room=None;lastprog=time.time();bestx=-1;scanstage=0;shotn=0
while time.time()-t0<560:
    s=drv.st()
    room=s.get('room_name')
    if dead():log('DIED');sys.exit(1)
    if room is None:
        time.sleep(0.25);continue
    HANDLED=('room_water_undynebridge','room_water_preundyne','room_water_waterfall4','room_water_waterfall2','room_water_onionsan','room_water12','room_water11','room_water_bird')
    if room!=cur_room:
        if cur_room is not None and room in HANDLED:
            log('handled room entered - exiting for redelegation',room)
            sys.exit(0)
        cur_room=room;bestx=-1;scanstage=0;lastprog=time.time();shotn+=1
        try:drv.shot('runs/devin_swe1/fwd_%d_%s.png'%(shotn,room))
        except Exception:pass
        log('ROOM',room,drv.pos(),'objs',s.get('objs'),'plot',s.get('plot'),'hp',s.get('hp'))
        time.sleep(0.4);continue
    if s.get('in_battle'):
        rlib.fleeif();continue
    if s.get('choicer'):
        log('CHOICER - halting',drv.pos(),(s.get('msg') or '')[-150:])
        drv.shot('runs/devin_swe1/fwd_choicer.png');sys.exit(2)
    if s.get('dialogue'):
        drv.tap('z',0.3);time.sleep(0.2);continue
    p=drv.pos()
    if p[0] is None:time.sleep(0.2);continue
    x,y=p
    if x>bestx+2:
        bestx=x;lastprog=time.time();scanstage=0
    if time.time()-lastprog<1.8:
        diag(['right'],0.3)
        continue
    scanstage+=1
    log('stuck',room,'x%d y%d stage%d'%(x,y,scanstage))
    if scanstage>12:
        log('EXHAUSTED',room,drv.pos())
        drv.shot('runs/devin_swe1/fwd_stuck.png');sys.exit(3)
    depth=40+scanstage*40
    key='down' if scanstage%2==1 else 'up'
    starty=y
    tscan=time.time()
    while time.time()-tscan<6 and abs((drv.pos()[1] or y)-starty)<depth:
        if dead():sys.exit(1)
        if drv.ib():drv.flee();continue
        diag(['right',key],0.25)
        p2=drv.pos()
        if p2[0] and p2[0]>x+3:
            log('unblocked at',p2);break
    lastprog=time.time()
log('final',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'))
