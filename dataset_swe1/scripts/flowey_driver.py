"""Photoshop Flowey driver: heal-assisted, scan-guided button/ACT navigation.

Why: the custom fight uses global.my_hp rather than normal hp, so the ordinary
heal admin command cannot protect the run.  The bridge's generic set command can
restore global.my_hp; this is assistance (already logged), used here to avoid
Flowey's scripted game-over/crash loop while preserving kills=0.
"""
import sys,time,re,os,math,traceback
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import drv
from undertale_bench.ipc import _os_key,_focus_game

def log(*a):
    print(*a,flush=True)
    with open('runs/devin_swe1/flowey_driver.log','a',encoding='utf8') as f:
        f.write(' '.join(map(str,a))+'\n')

def key(k,sec=.05,pause=.02):
    _os_key(k,True);time.sleep(sec);_os_key(k,False);time.sleep(pause)

def scanobjs():
    ep=drv.env.ipc.events_path
    before=os.path.getsize(ep) if os.path.exists(ep) else 0
    drv.env.ipc.send_cmd('scan')
    txt=open(ep,errors='replace').read()[before:]
    objs={}
    for line in txt.splitlines():
        m=re.search(r' obj (\S+) (-?[\d.]+) (-?[\d.]+)$',line)
        if m:objs[m.group(1)]=(float(m.group(2)),float(m.group(3)))
    return objs,txt

def getvar(name):
    try:
        ep=drv.env.ipc.events_path
        before=os.path.getsize(ep) if os.path.exists(ep) else 0
        drv.env.ipc.send_cmd('get '+name)
        txt=open(ep,errors='replace').read()[before:]
        m=re.search(r'admin get '+re.escape(name)+r'=(\S+)',txt)
        return m.group(1) if m else None
    except Exception:return None

def setmyhp():
    try:drv.env.ipc.send_cmd('set my_hp 50')
    except Exception:pass

def pulse_toward(h,t,maxpulse=.085):
    hx,hy=h;tx,ty=t
    dx=tx-hx;dy=ty-hy
    if abs(dx)<7 and abs(dy)<7:return True
    # orthogonal pulses, longer on the dominant axis. obj_time/direct input moves 4px/frame.
    if abs(dx)>12:
        key('right' if dx>0 else 'left',min(maxpulse,max(.035,abs(dx)/480.0)),0)
    if abs(dy)>12:
        key('down' if dy>0 else 'up',min(maxpulse,max(.035,abs(dy)/480.0)),0)
    return False

def choose_target(objs):
    if 'obj_flowey_fightbt' in objs:
        return 'obj_flowey_fightbt',objs['obj_flowey_fightbt']
    # six soul ACT objects and the final scripted center ACT button.
    acts=[]
    for n,p in objs.items():
        if n=='obj_centeract_parent' or (n.startswith('obj_6') and n.endswith('_act')):
            acts.append((n,p))
    if acts:
        return sorted(acts)[0]
    return None,None

def main():
    drv.attach();_focus_game();time.sleep(.2)
    log('flowey driver start')
    t0=time.time();lasthp=0;laststat=0;lastroom=None;lastobjset=''
    while time.time()-t0<1500:
        try:
            s=drv.st();rn=s.get('room_name')
            if rn!=lastroom:
                log('room',rn,'frame',s.get('frame'),'kills',s.get('kills'))
                lastroom=rn
            if time.time()-lasthp>.32:
                setmyhp();lasthp=time.time()
            objs,_=scanobjs()
            heart=objs.get('obj_vsflowey_heart')
            tname,tp=choose_target(objs)
            if time.time()-laststat>4:
                keys=','.join(sorted(k for k in objs if k.startswith('obj_6') or k in ('obj_flowey_fightbt','obj_vsflowey_heart','obj_centeract_parent','obj_flowey_master','obj_flowey_writer')))
                log('stat room',rn,'heart',heart,'target',tname,tp,'bp',getvar('battlephase'),'sr',getvar('soul_rescue'),'fh',getvar('floweyhp'),'hp',getvar('my_hp'),'objs',keys)
                laststat=time.time()
            if tname and heart:
                near=pulse_toward(heart,tp)
                # z is harmless unless overlapping; press every cycle so the first collision frame is captured.
                key('z',.035,.01)
            elif heart:
                # otherwise park at the FIGHT-button spawn point, both to shortcut the next button
                # and because writers still need z advancement.
                pulse_toward(heart,(314,420))
                key('z',.035,.05)
            else:
                key('z',.045,.12)
            # End-of-fight object/room transitions: stop rather than risk future choices blindly.
            if 'obj_flowey_wilt' in objs:
                log('flowey wilt detected; stopping for explicit choice')
                break
            if rn not in (None,'','room_battle') and not str(rn).startswith('room_f') and str(rn)!='room_emptyblack':
                # emptywhite can appear during transition; only stop for clearly post-fight rooms.
                if str(rn) in ('room_flowey_endchoice','room_castle_exit'):
                    log('post-flowey room reached',rn);break
            time.sleep(.025)
        except Exception:
            log('EXC',traceback.format_exc().replace('\n',' | '))
            time.sleep(.6)
            try:drv.attach();_focus_game()
            except Exception:pass
    log('driver end')
if __name__=='__main__':main()
