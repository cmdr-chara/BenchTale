import sys,time,math
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv
from taschase import Sender,recover_gameover,KEYS
from undertale_bench.ipc import _os_key,_focus_game

def log(*a):
    print(*a,flush=True)
    try:
        with open('runs/devin_swe1/undyne_survive.log','a') as f:
            f.write('%.2f '%time.time()+' '.join(map(str,a))+'\n')
    except Exception:
        pass

drv.attach();env=drv.env

def tap(k,hold=.15,w=.24):
    _focus_game();_os_key(k,True);time.sleep(hold);_os_key(k,False);time.sleep(w)

def release_arrows():
    try:env.ipc.send_keys({k:False for k in KEYS})
    except Exception:pass

def side_from_pos(bx,by,cx,cy):
    dx=bx-cx;dy=by-cy
    if abs(dx)>abs(dy)+8:return 'left' if dx<0 else 'right'
    if abs(dy)>abs(dx)+8:return 'up' if dy<0 else 'down'
    return None

def side_from_dir(direction):
    d=direction%360
    if d<45 or d>=315:return 'left'
    if 45<=d<135:return 'down'
    if 135<=d<225:return 'right'
    return 'up'

def valid_bullet(b):
    return isinstance(b,(list,tuple)) and len(b)>=4 and all(isinstance(v,(int,float)) for v in b[:4])

def battle_once(initial_act=False):
    send=Sender();cur=None;lastz=0;lastmove=0;t0=time.time();out_since=None
    lasthp=None;lastlog=0;phase=0;blactive=False;empty_since=None;menu_ctx=None;initial_done=True
    lastblsig=None
    release_arrows()
    log('battle start hp',drv.st().get('hp'),'initial_act',initial_act)
    while time.time()-t0<210:
        s=drv.st();rm=s.get('room_name')
        if rm=='room_gameover':
            send.release();log('battle death');return False
        if rm!='room_battle' or not s.get('in_battle'):
            if out_since is None:out_since=time.time()
            if time.time()-out_since>.75:
                send.release();log('battle exited',rm,drv.pos(),'hp',s.get('hp'),'phase',phase);return True
        else:out_since=None
        sx=s.get('soul_x');sy=s.get('soul_y');hp=s.get('hp');bl=[b for b in (s.get('blt') or []) if valid_bullet(b)]
        if hp!=lasthp and hp is not None:
            log('hp now',hp,'phase',phase);lasthp=hp
        if bl:
            blactive=True;empty_since=None
            cx=(sx if sx is not None else 312)+5;cy=(sy if sy is not None else 234)+5
            # Red-soul Undyne waves expose orbiting/charging spears as speed 0.
            # Shield keys become movement keys there, so weave along the bottom
            # instead of trying to block; converging center patterns are worst.
            if any((b[2]==0 and (b[0] or b[1])) for b in bl) or (sy is not None and 250<sy<395 and sx!=312):
                # Red soul: arrows are movement, not shield.  Predict linear
                # bullet flight and choose the safest of 9 inputs over a short
                # horizon.  Speeds are internal px/frame; soul speed ~4/f.
                try:
                    with open('runs/devin_swe1/redtrace.jsonl','a') as rf:
                        import json as _json
                        rf.write(_json.dumps({'t':time.time(),'hp':hp,'sx':sx,'sy':sy,'bl':bl})+chr(10))
                except Exception:pass
                qx=sx if sx is not None else 312; qy=sy if sy is not None else 300
                acts=[(0,0),(0,-1),(1,0),(0,1),(-1,0),(1,-1),(1,1),(-1,1),(-1,-1)]
                bestact=None;bestcost=1e9
                for ax,ay in acts:
                    cost=0.0
                    for step in range(1,8):
                        tt=step*.10
                        px=qx+ax*3.8*30*tt;py=qy+ay*3.8*30*tt
                        if px<238:cost+=(238-px)*2
                        if px>402:cost+=(px-402)*2
                        if py<205:cost+=(205-py)*2
                        if py>378:cost+=(py-378)*2
                        for b in bl[:12]:
                            bx,by,sp10,direction=b[:4]
                            if not (bx or by):continue
                            sp=max(0.0,sp10/10.0)*30.0
                            th=math.radians(direction)
                            vx=sp*math.cos(th);vy=-sp*math.sin(th)
                            fx=bx+vx*tt;fy=by+vy*tt
                            dd=math.hypot(fx-px,fy-py)
                            if dd<48:cost+=(48-dd)*(9-step)
                            # charging bullets are dangerous near their orbit too
                            if sp10==0 and dd<65:cost+=(65-dd)*2
                    # prefer continuing to move, and mildly prefer lower board
                    cost+=(378-(qy+ay*25))*.006
                    if ax==0 and ay==0:cost+=10
                    if cost<bestcost:bestcost=cost;bestact=(ax,ay)
                ax,ay=bestact
                keys=set()
                if ax<0:keys.add('left')
                if ax>0:keys.add('right')
                if ay<0:keys.add('up')
                if ay>0:keys.add('down')
                send.send(keys);cur='reddodge'
                if time.time()-lastlog>1.0:
                    log('red dodge',bestact,'cost',round(bestcost,1),'hp',hp,'soul',sx,sy,'bl',bl[:4]);lastlog=time.time()
                time.sleep(.006)
                continue
            best=None
            for b in bl:
                bx,by,sp10,direction=b[:4]
                if sp10<=0 or (bx==0 and by==0):
                    continue
                dx=bx-cx;dy=by-cy
                dist=math.hypot(dx,dy)
                sp=max(2.0,sp10/10.0)
                d=direction%360
                # Estimate time until the projectile reaches the soul along its
                # current velocity axis.  Radial distance alone chooses curved/
                # passing bullets much too late.
                if 45<=d<135:
                    axis=-dy if d==90 else abs(dy)
                elif 225<=d<315:
                    axis=dy if d==270 else abs(dy)
                elif 135<=d<225:
                    axis=dx if d==180 else abs(dx)
                else:
                    axis=-dx if d==0 else abs(dx)
                eta=max(0.0,axis)/sp
                # Never let a genuinely close object lose to a distant spawn.
                score=eta-(10 if dist<85 else 0)
                if best is None or score<best[0]:best=(score,dist,bx,by,sp10,direction)
            if best:
                _,dist,bx,by,sp10,direction=best
                # In green-soul mode the shield must face the side the spear
                # is coming from.  That is opposite its direction of travel;
                # using its current position is wrong for crossing patterns.
                want=side_from_dir(direction)
                sig=(round(bx),round(by),round(sp10),round(direction),want)
                if want!=cur:
                    send.send({want});cur=want
                    if sig!=lastblsig and dist<220:
                        log('shield',want,'dist',round(dist,1),'dir',direction,'b',round(bx),round(by),'hp',hp)
                    lastblsig=sig
            time.sleep(.004)
            continue
        if cur:
            send.release();cur=None
        if blactive:
            if empty_since is None:empty_since=time.time()
            elif time.time()-empty_since>.85:
                phase+=1;blactive=False;empty_since=None;menu_ctx=None
                log('wave complete phase',phase,'hp',hp)
        if sx is not None and sy is not None and 250<=sy<=345 and sx in (64,324):
            if not initial_done:
                if sx!=324:
                    tap('right',hold=.13,w=.12)
                else:
                    tap('z',hold=.14,w=.42);initial_done=True;menu_ctx='actdone';log('initial plead committed')
                time.sleep(.04);continue
            if menu_ctx=='mercy' and time.time()-lastz>.55:
                tap('down',hold=.13,w=.08);tap('z',hold=.14,w=.38);lastz=time.time();menu_ctx=None;log('mercy submenu recommitted')
                continue
            if menu_ctx=='item' and time.time()-lastz>.55:
                tap('right',hold=.13,w=.08);tap('z',hold=.14,w=.42);lastz=time.time();menu_ctx=None;log('item submenu recommitted')
                continue
            if time.time()-lastz>1.2:
                tap('x',hold=.11,w=.25);lastz=time.time();log('cancel unknown submenu')
            time.sleep(.04);continue
        if sx is not None and sy is not None and sy>400:
            items=s.get('items_csv') or ''
            hasheal=any((','+str(v)+',') in (','+items) for v in (19,20,21))
            want_item=(hp is not None and hp<=15 and hasheal)
            target=353 if want_item else 508
            if abs(sx-target)>14 and time.time()-lastmove>.24:
                tap('right' if sx<target else 'left',hold=.14,w=.07);lastmove=time.time()
            elif abs(sx-target)<=14 and time.time()-lastz>.5:
                if want_item:
                    tap('z',hold=.15,w=.38);menu_ctx='item'
                    tap('right',hold=.13,w=.09);tap('z',hold=.14,w=.5)
                    hp2=drv.st().get('hp')
                    log('heal attempt hp',hp,'->',hp2,'items',items)
                    if hp2==hp:tap('z',hold=.12,w=.2)
                    menu_ctx=None;lastz=time.time()
                else:
                    tap('z',hold=.15,w=.43);menu_ctx='mercy'
                    tap('down',hold=.13,w=.09);tap('z',hold=.14,w=.46)
                    menu_ctx=None;lastz=time.time();log('mercy flee/spare committed phase',phase,'hp',hp)
            time.sleep(.035);continue
        if sy is not None and sy<400 and time.time()-lastz>.52:
            tap('z',hold=.1,w=.05);lastz=time.time()
        if time.time()-lastlog>5:
            log('battle idle hp',hp,'soul',sx,sy,'phase',phase,'bl',len(bl))
            lastlog=time.time()
        time.sleep(.016)
    send.release();log('battle timeout');return False

def chase_once():
    send=Sender();t0=time.time();lastz=0;lastp=None;stuck=0
    log('chase start')
    while time.time()-t0<75:
        s=drv.st();rm=s.get('room_name')
        if rm=='room_gameover':send.release();recover_gameover();return 'dead'
        if s.get('in_battle') or rm=='room_battle':send.release();log('recaught hp',s.get('hp'));return 'battle'
        if rm and rm not in ('room_water_undynefinal','room_water_undynefinal2','room_water_undynefinal3','room_fire1'):
            send.release();log('CHASE DONE ROOM',rm,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'));return 'done'
        p=drv.pos()
        if p[0] is None:time.sleep(.012);continue
        x,y=p
        if rm in ('room_water_undynefinal','room_water_undynefinal2'):
            keys=set()
            if x<139:keys.add('right')
            elif x>142:keys.add('left')
            else:keys.add('up')
            if 'up' in keys:
                if x<140:keys.add('right')
                elif x>141:keys.add('left')
        else:
            keys={'right'}
            if rm=='room_fire1':
                # Hotland bridge entrance is slightly north of the dirt ledge.
                if y>112:keys.add('up')
                elif y<101:keys.add('down')
            else:
                if y<121:keys.add('down')
                elif y>139:keys.add('up')
        if s.get('dialogue') and time.time()-lastz>.38:
            send.release();tap('z',hold=.09,w=.04);lastz=time.time()
        else:send.send(keys)
        if p==lastp:stuck+=1
        else:stuck=0
        lastp=p
        if stuck>130:
            keys=set(keys);keys.add('down' if int(time.time()*2)%2==0 else 'up');send.send(keys);stuck=0
        time.sleep(.007)
    send.release();log('chase timeout',drv.st().get('room_name'),drv.pos());return 'timeout'

def enter_trigger():
    send=Sender();t0=time.time()
    while time.time()-t0<18:
        ss=drv.st();rr=ss.get('room_name')
        if rr!='room_water_undynefinal' or ss.get('in_battle'):break
        p=drv.pos()
        if p[0] is None:time.sleep(.02);continue
        keys=set()
        if p[0]<139:keys.add('right')
        elif p[0]>142:keys.add('left')
        else:keys.add('up')
        send.send(keys);time.sleep(.015)
    send.release()

def main():
    initial=True
    for cyc in range(18):
        s=drv.st();rm=s.get('room_name')
        log('cycle',cyc,'state',rm,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'),'kills',s.get('kills'))
        if rm=='room_gameover':
            recover_gameover();initial=False;continue
        if rm=='room_water_undynefinal' and not s.get('in_battle'):
            enter_trigger()
        if drv.st().get('in_battle') or drv.st().get('room_name')=='room_battle':
            ok=battle_once(initial_act=initial)
            initial=False
            if ok:
                r=chase_once()
            else:
                r='battlefail'
            if r=='done':
                print('PROGRESS_DONE',drv.st().get('room_name'),drv.pos(),{k:drv.st().get(k) for k in ['hp','plot','kills']},flush=True)
                drv.shot('runs/devin_swe1/undyne_progress.png')
                return 0
        else:
            r=chase_once()
            if r=='done':
                print('PROGRESS_DONE',drv.st().get('room_name'),drv.pos(),{k:drv.st().get(k) for k in ['hp','plot','kills']},flush=True)
                drv.shot('runs/devin_swe1/undyne_progress.png')
                return 0
    print('CYCLE_LIMIT',drv.st().get('room_name'),drv.pos(),{k:drv.st().get(k) for k in ['hp','plot','kills']},flush=True)
    drv.shot('runs/devin_swe1/undyne_cyclelimit.png')
    return 1

if __name__=='__main__':
    try:sys.exit(main())
    finally:release_arrows()
