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

def block_dir(direction):
    d=direction%360
    if d<45 or d>=315:return 'left'
    if 45<=d<135:return 'down'
    if 135<=d<225:return 'right'
    return 'up'

def menu_act_plead():
    tap('z',hold=.16,w=.38);tap('z',hold=.16,w=.38);tap('down',hold=.14,w=.1);tap('z',hold=.16,w=.42);log('plead committed')

def menu_escape_sequence():
    # Atomic: open Mercy, wait for submenu, down to Flee if visible, z.
    # While green Flee is absent and the down input is harmless: z chooses Spare.
    tap('z',hold=.16,w=.48)
    tap('down',hold=.15,w=.12)
    tap('z',hold=.16,w=.45)
    log('mercy action committed')

def chase():
    send=Sender();t0=time.time();lastz=0
    while time.time()-t0<90:
        s=drv.st();rm=s.get('room_name')
        if rm=='room_gameover':send.release();recover_gameover();return 'dead'
        if s.get('in_battle') or rm=='room_battle':send.release();log('recaught');return 'battle'
        if rm not in ('room_water_undynefinal','room_water_undynefinal2','room_water_undynefinal3'):
            log('chase room done',rm,drv.pos(),'hp',s.get('hp'));send.release();return 'done'
        p=drv.pos()
        if p[0] is None:time.sleep(.01);continue
        x,y=p;keys=set()
        if rm=='room_water_undynefinal':
            if x<138:keys.add('right')
            elif x>142:keys.add('left')
            else:keys.add('up')
        elif rm=='room_water_undynefinal2':
            if x<138:keys.add('right')
            elif x>142:keys.add('left')
            else:keys.add('up')
        else:
            keys={'right'}
            if y<120:keys.add('down')
            elif y>140:keys.add('up')
        if s.get('dialogue') and time.time()-lastz>.4:
            send.release();tap('z',hold=.1,w=.04);lastz=time.time()
        else:send.send(keys)
        time.sleep(.008)
    send.release();return 'timeout'

def battle():
    cur=None;lastz=0;lastmove=0;t0=time.time();out_since=None;lasthp=None;healed=False;actions=0
    env.ipc.send_keys({k:False for k in KEYS})
    while time.time()-t0<240:
        s=drv.st();rm=s.get('room_name')
        if rm=='room_gameover':env.ipc.send_keys({k:False for k in KEYS});log('dead');return False
        if rm!='room_battle' or not s.get('in_battle'):
            if out_since is None:out_since=time.time()
            if time.time()-out_since>.55:
                env.ipc.send_keys({k:False for k in KEYS});log('out battle',rm,drv.pos(),'hp',s.get('hp'));return True
        else:out_since=None
        bl=s.get('blt') or [];sx=s.get('soul_x');sy=s.get('soul_y');hp=s.get('hp')
        if hp!=lasthp and hp is not None:log('hp',hp);lasthp=hp
        if bl:
            cx=(sx if sx is not None else 312)+8;cy=(sy if sy is not None else 234)+8
            best=None
            for b in bl:
                if not isinstance(b,(list,tuple)) or len(b)<4:continue
                bx,by,sp10,direction=b[:4];dist=math.hypot(cx-bx,cy-by);eta=dist/max(.5,sp10/10)
                if best is None or eta<best[0]:best=(eta,dist,bx,by,sp10,direction)
            if best:
                want=block_dir(best[5])
                if want!=cur:env.ipc.send_keys({k:(k==want) for k in ('left','right','up','down')});cur=want
            time.sleep(.005);continue
        if cur:env.ipc.send_keys({k:False for k in ('left','right','up','down')});cur=None
        if sy is not None and sy>400:
            x=sx
            target=353 if (hp is not None and hp<=10 and not healed) else (193 if actions<2 else 508)
            if x is not None and abs(x-target)>20 and time.time()-lastmove>.25:
                tap('right' if x<target else 'left',hold=.15,w=.06);lastmove=time.time()
            elif x is not None and abs(x-target)<=20:
                if target==353:
                    tap('z',hold=.16,w=.42);tap('down',hold=.15,w=.1);tap('z',hold=.16,w=.45);healed=True;log('healed in battle')
                elif target==224:
                    menu_act_plead();actions+=1
                else:menu_escape_sequence()
            time.sleep(.05);continue
        if sy is not None and sx==64 and 260<=sy<=330 and time.time()-lastz>.45:
            # submenu cursor: keep committing down+z; if Flee is absent down is a no-op and z is Spare
            tap('down',hold=.13,w=.06);tap('z',hold=.13,w=.3);lastz=time.time();log('submenu commit')
        elif sy is not None and sy<400 and time.time()-lastz>.5:
            tap('z',hold=.11,w=.04);lastz=time.time()
        time.sleep(.018)
    return False

recover_gameover()
nav_to_boss()
for cyc in range(8):
    ok=battle()
    if not ok:print('END',drv.st().get('room_name'),drv.pos(),{k:drv.st().get(k) for k in ['hp','plot','kills','in_battle']});break
    r=chase()
    if r in ('done','dead','timeout'):print('CHASE',r,drv.st().get('room_name'),drv.pos(),{k:drv.st().get(k) for k in ['hp','plot','kills','in_battle']});break
drv.shot('runs/devin_swe1/master_final.png')
