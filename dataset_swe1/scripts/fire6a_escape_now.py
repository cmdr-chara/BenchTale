import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv
from undertale_bench.ipc import _os_key,_focus_game
KEYS=['left','right','up','down']

def setkeys(want):
    want=set(want)
    for k in KEYS:
        _os_key(k,k in want)

def release():setkeys([])

def osnav(tx,ty,tol=2.5,timeout=10):
    t0=time.time();cur=None;last=None;stall=0;jig=0
    while time.time()-t0<timeout:
        s=drv.st();rm=s.get('room_name')
        if rm!='room_fire6A':
            release();return ('room',rm,drv.pos())
        if s.get('in_battle'):
            release();return ('battle',rm,drv.pos())
        p=drv.pos();x,y=p
        if x is None:time.sleep(.03);continue
        if abs(x-tx)<=tol and abs(y-ty)<=tol:
            release();return ('ok',rm,p)
        keys=set()
        if x<tx-tol:keys.add('right')
        elif x>tx+tol:keys.add('left')
        if y<ty-tol:keys.add('down')
        elif y>ty+tol:keys.add('up')
        if p==last:
            stall+=1
            if stall>12:
                jig+=1
                if 'left' in keys or 'right' in keys:keys.add('down' if jig%2 else 'up')
                else:keys.add('right' if jig%2 else 'left')
                if stall>30:stall=0
        else:stall=0
        last=p
        kk=tuple(sorted(keys))
        if kk!=cur:setkeys(keys);cur=kk
        time.sleep(.025)
    release();return ('timeout',rm,drv.pos())

def main():
    drv.attach();_focus_game();release()
    print('start',drv.st().get('room_name'),drv.pos(),flush=True)
    route=[(280,130),(313,130),(316,100),(316,70),(316,46),(298,22),(280,4)]
    for wp in route:
        r=osnav(*wp,tol=2.5,timeout=9)
        print('wp',wp,r,flush=True)
        if r[0]=='room':return 0
        if r[0]!='ok':return 2
        time.sleep(.08)
    # final commitment north through the door seam
    setkeys(['up']);time.sleep(1.2);release()
    print('final',drv.st().get('room_name'),drv.pos(),'plot',drv.st().get('plot'),'hp',drv.st().get('hp'),'objs',drv.st().get('objs'),flush=True)
    drv.shot('runs/devin_swe1/fire6a_escape_now_end.png')
    return 0 if drv.st().get('room_name')!='room_fire6A' else 3
if __name__=='__main__':sys.exit(main())
