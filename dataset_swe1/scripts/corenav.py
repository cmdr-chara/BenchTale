import time,sys
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,precise

def log(*a):print(*a,flush=True)

def handle_blockers():
    s=drv.st()
    if s.get('room_name')=='room_fastbattle':
        precise.rel()
        try:
            import laserfast
            laserfast.dodge_colorwall_framestep()
        except Exception as e:log('fastbattle dodge err',type(e).__name__,e)
        return 'fastbattle'
    if s.get('in_battle'):
        precise.rel();time.sleep(.15)
        log('BATTLE start bg',s.get('battlegroup'),'hp',s.get('hp'),'pos',drv.pos())
        if s.get('battlegroup')==59:
            import madjick
            ok=madjick.solve_current()
        elif s.get('battlegroup')==60:
            import knight
            ok=knight.solve_current()
        else:
            import litebattle
            ok=litebattle.flee_current()
        log('BATTLE end ok',ok,'hp',drv.st().get('hp'),'room',drv.st().get('room_name'),'pos',drv.pos())
        return 'battle_dead' if not ok and drv.st().get('room_name')=='room_gameover' else 'battle'
    if s.get('dialogue') or s.get('interact') or s.get('choicer'):
        precise.rel()
        drv.tap('z',.12);time.sleep(.2)
        return 'dialogue'
    return None

def move_x(tx,tol=2,timeout=8):
    precise.focus();t0=time.time();last=None;still=0
    while time.time()-t0<timeout:
        b=handle_blockers()
        if b=='battle_dead':return 'dead'
        if b:continue
        x,y=drv.pos()
        if x is None:time.sleep(.03);continue
        if abs(x-tx)<=tol:precise.rel();time.sleep(.025);return True
        precise.setdir(1 if x<tx else -1,0)
        time.sleep(.018)
        if last==x:still+=1
        else:still=0;last=x
        if still>50:precise.rel();return 'stuck'
    precise.rel();return 'timeout'

def move_y(ty,tol=2,timeout=8):
    precise.focus();t0=time.time();last=None;still=0
    while time.time()-t0<timeout:
        b=handle_blockers()
        if b=='battle_dead':return 'dead'
        if b:continue
        x,y=drv.pos()
        if y is None:time.sleep(.03);continue
        if abs(y-ty)<=tol:precise.rel();time.sleep(.025);return True
        precise.setdir(0,1 if y<ty else -1)
        time.sleep(.018)
        if last==y:still+=1
        else:still=0;last=y
        if still>50:precise.rel();return 'stuck'
    precise.rel();return 'timeout'

def wp(tx,ty,timeout=8):
    r1=move_x(tx,timeout=timeout)
    if r1 is not True:return r1
    r2=move_y(ty,timeout=timeout)
    if r2 is not True:return r2
    return True

def rel():precise.rel()
