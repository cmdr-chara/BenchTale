import sys,time,math
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from taschase import Sender,recover_gameover,KEYS
from undertale_bench.ipc import _os_key,_focus_game
from rlib import log

drv.attach();env=drv.env

def tap(k,hold=.16,w=.24):
    _focus_game();_os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(w)

def nav_to_boss():
    send=Sender();way=[(145,640),(145,535)];wi=0;t0=time.time();lastz=0
    while time.time()-t0<55:
        s=drv.st();rm=s.get('room_name')
        if rm=='room_gameover':send.release();recover_gameover();wi=0;continue
        if rm!='room_water_undynefinal' or s.get('in_battle'):
            log('enter battle/room',rm,drv.pos(),'hp',s.get('hp'));send.release();return
        p=drv.pos()
        if p[0] is None:time.sleep(.02);continue
        x,y=p
        if wi<len(way):
            tx,ty=way[wi]
            if abs(x-tx)<=2 and abs(y-ty)<=2:log('wp',way[wi],p);wi+=1;continue
            keys=set()
            if abs(x-tx)>1:keys.add('right' if tx>x else 'left')
            if abs(y-ty)>1:keys.add('down' if ty>y else 'up')
        else:keys={'up'}
        if s.get('dialogue') and time.time()-lastz>.45:
            send.release();tap('z',hold=.12,w=.08);lastz=time.time()
        else:send.send(keys)
        time.sleep(.014)
    send.release()

def block_dir(direction):
    # GM directions: 0 right, 90 up, 180 left, 270 down. Shield the side the spear comes from.
    d=direction%360
    if d<45 or d>=315:return 'left'
    if 45<=d<135:return 'down'
    if 135<=d<225:return 'right'
    return 'up'

def battle():
    cur=None;phase=0;active=False;empty_since=None;lastz=0;menu_stage='main';lastmove=0;t0=time.time();lastlog=0
    env.ipc.send_keys({k:False for k in KEYS})
    while time.time()-t0<240:
        s=drv.st();rm=s.get('room_name')
        if rm=='room_gameover':env.ipc.send_keys({k:False for k in KEYS});log('died phase',phase);return False
        if rm!='room_battle' or not s.get('in_battle'):
            env.ipc.send_keys({k:False for k in KEYS});log('OUT OF BATTLE',rm,drv.pos(),'phase',phase,'hp',s.get('hp'));return True
        bl=s.get('blt') or [];sx=s.get('soul_x');sy=s.get('soul_y');hp=s.get('hp')
        if bl:
            active=True;empty_since=None
            cx=(sx if sx is not None else 312)+8;cy=(sy if sy is not None else 234)+8
            best=None
            for b in bl:
                if not isinstance(b,(list,tuple)) or len(b)<4:continue
                bx,by,sp10,direction=b[:4]
                dist=math.hypot(cx-bx,cy-by);eta=dist/max(.5,sp10/10)
                if best is None or eta<best[0]:best=(eta,dist,bx,by,sp10,direction)
            if best:
                want=block_dir(best[5])
                if want!=cur:
                    env.ipc.send_keys({k:(k==want) for k in ('left','right','up','down')});cur=want
                    if best[1]<120:log('shield',want,'d',round(best[1],1),'dir',best[5],'hp',hp,'ph',phase)
            time.sleep(.006);continue
        if cur:
            env.ipc.send_keys({k:False for k in ('left','right','up','down')});cur=None
        if active:
            if empty_since is None:empty_since=time.time()
            elif time.time()-empty_since>.9:
                phase+=1;active=False;empty_since=None;menu_stage='main';log('phase complete',phase,'hp',hp)
        # command row y~446: select mercy, then spare/flee
        if sy is not None and sy>400:
            x=sx
            if menu_stage=='main':
                if x is not None and abs(x-508)>20 and time.time()-lastmove>.25:
                    tap('right' if x<508 else 'left',hold=.15,w=.05);lastmove=time.time()
                elif x is not None and abs(x-508)<=20:
                    tap('z',hold=.15,w=.35);menu_stage='mercy';log('open mercy','phase',phase,'hp',hp)
            elif menu_stage=='mercy':
                if phase>=6:
                    tap('down',hold=.15,w=.08);tap('z',hold=.15,w=.4);log('FLEE SELECT hp',hp)
                else:
                    tap('z',hold=.15,w=.35);log('SPARE SELECT','phase',phase,'hp',hp)
                menu_stage='wait'
            time.sleep(.08);continue
        # advance attack-intro and post-action writers while not on command row
        if sy is not None and sy<400 and time.time()-lastz>.55:
            tap('z',hold=.11,w=.04);lastz=time.time()
        if time.time()-lastlog>5:
            log('battle idle phase',phase,'hp',hp,'sx',sx,'sy',sy);lastlog=time.time()
        time.sleep(.025)
    env.ipc.send_keys({k:False for k in KEYS});return False

recover_gameover()
nav_to_boss()
battle()
drv.shot('runs/devin_swe1/undyne_master_end.png')
print('END',drv.st().get('room_name'),drv.pos(),{k:drv.st().get(k) for k in ['hp','plot','interact','dialogue','in_battle','kills']})
