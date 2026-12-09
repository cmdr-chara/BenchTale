import sys,time,re,os
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import drv
from undertale_bench.ipc import _os_key,_focus_game

def log(*a):print(*a,flush=True)
def key(k,sec=.055,pause=.08):_os_key(k,True);time.sleep(sec);_os_key(k,False);time.sleep(pause)
def scanobjs():
    ep=drv.env.ipc.events_path
    before=os.path.getsize(ep) if os.path.exists(ep) else 0
    drv.env.ipc.send_cmd('scan')
    time.sleep(.10)
    txt=open(ep,errors='replace').read()[before:]
    objs={}
    for line in txt.splitlines():
        m=re.search(r' obj (\S+) (-?[\d.]+) (-?[\d.]+)$',line)
        if m:objs[m.group(1)]=(float(m.group(2)),float(m.group(3)))
    return objs,txt

def main():
    drv.attach();_focus_game();time.sleep(.2)
    t0=time.time();found=False;scans=0
    while time.time()-t0<180:
        key('z',.045,.18)
        if time.time()-t0>1 and int((time.time()-t0)*10)%7==0:
            pass
        # scan roughly once per second; z presses are safe because the fake heart starts between buttons.
        if time.time()%1.0<0.25:
            scans+=1
            try:
                objs,txt=scanobjs()
                if 'obj_anybt' in objs or 'obj_fakeheart' in objs:
                    log('choice objects appeared',objs.get('obj_anybt'),objs.get('obj_fakeheart'),'scan',scans)
                    found=True;break
            except Exception as e:log('scanerr',e)
        if int(time.time()-t0)%10==0:
            pass
    if not found:
        log('timeout waiting for choice; shot saved');drv.shot('runs/devin_swe1/asgore_choice_timeout.png');return 2
    time.sleep(.2)
    objs,txt=scanobjs();log('pre move objs',objs)
    hx,hy=objs.get('obj_fakeheart',(320,310))
    # Move onto the RIGHT button (SPARE). Pulse and rescan; never touch the left FIGHT button.
    for i in range(35):
        if hx>452:
            break
        key('right',.10,.08)
        try:
            objs,_=scanobjs();hx,hy=objs.get('obj_fakeheart',(hx,hy))
            log('move scan',i,hx,hy)
        except Exception as e:log('movescanerr',e)
    # settle exactly into the spare button if slightly short/overshot; width is generous.
    if hx<452:
        key('right',.25,.15)
    elif hx>552:
        while hx>520:
            key('left',.07,.08)
            objs,_=scanobjs();hx,hy=objs.get('obj_fakeheart',(hx,hy))
            log('left correct',hx)
    time.sleep(.25)
    drv.shot('runs/devin_swe1/asgore_before_spare.png')
    log('pressing spare at fakeheart',hx,hy)
    key('z',.06,.4)
    time.sleep(1)
    drv.shot('runs/devin_swe1/asgore_after_spare.png')
    s=drv.st();log('post spare state',s.get('room_name'),s.get('myfight'),s.get('soul_x'),s.get('soul_y'),s.get('kills'))
    return 0
if __name__=='__main__':raise SystemExit(main())
