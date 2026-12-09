import sys,time,re,os,traceback
sys.path.insert(0,'runs/devin_swe1')
sys.path.insert(0,'env')
import drv
from undertale_bench.keys import KEY_NAMES

LOG='runs/devin_swe1/flowey_auto.log'
ACTS=('obj_flowey_fightbt','obj_centeract_parent','obj_6knife_act','obj_6glove_act','obj_6shoe_act','obj_6book_act','obj_6pan_act','obj_6gun_act')
HEART='obj_vsflowey_heart'

def log(*a):
    s=' '.join(str(x) for x in a)
    print(s,flush=True)
    with open(LOG,'a',encoding='utf-8') as f:f.write(time.strftime('%H:%M:%S ')+s+'\n')

def combo(ipc,keys,cmds=(),wait=True,timeout=8):
    ipc._seq += 1
    seq=ipc._seq
    lines=[f'seq {seq}']+list(cmds)+[f'{k} {1 if keys.get(k) else 0}' for k in KEY_NAMES]
    tmp=ipc.cmd_path.with_suffix('.tmp')
    body='\n'.join(lines)+'\n'
    for _ in range(1000):
        try:
            tmp.write_text(body)
            tmp.replace(ipc.cmd_path)
            break
        except (PermissionError,FileNotFoundError):
            time.sleep(.005)
    else:raise TimeoutError('cmd locked')
    if wait:return ipc.wait_ack(seq,timeout=timeout)
    return seq

def latest_scan(ipc,tailchars=50000):
    try:
        txt=open(ipc.events_path,errors='replace').read()[-tailchars:]
    except Exception:
        return {},{}
    marks=list(re.finditer(r'(?:^|\n)\d+ \d+ admin scan n=\d+',txt))
    objs={}
    if marks:
        if len(marks)>=2:
            seg=txt[marks[-2].end():marks[-1].start()]
        else:
            seg=txt[:marks[-1].start()]
        for m in re.finditer(r'(?:^|\n)\d+ obj (\S+) (-?[\d.]+) (-?[\d.]+)(?=\r?\n)',seg):
            try:objs[m.group(1)]=(float(m.group(2)),float(m.group(3)))
            except Exception:pass
    vals={}
    # Use the newest get result for each variable anywhere near the tail.
    for m in re.finditer(r'admin get (\w+)=(-?[\d.]+)',txt):
        try:vals[m.group(1)]=float(m.group(2))
        except Exception:pass
    return objs,vals

def desire(hx,hy,tx,ty,dead=7,hyst=18):
    keys={}
    dx=tx-hx;dy=ty-hy
    if dx>hyst:keys['right']=True
    elif dx<-hyst:keys['left']=True
    if dy>hyst:keys['down']=True
    elif dy<-hyst:keys['up']=True
    return keys,dx,dy

def main():
    open(LOG,'w').write('flowey_auto start\n')
    drv.attach()
    ipc=drv.env.ipc
    log('attached room',drv.st().get('room_name'))
    held={}; zheld=False; zcool=0; lastassist=0; laststat=0; lastscan=0; objs={}; vals={}
    start=time.time(); scan_count=0; ztap=False
    # advance room_f_phrase dialogue until the battle room is entered
    while True:
        s=drv.st();rn=s.get('room_name')
        if rn=='room_floweyx':break
        if rn!='room_f_phrase':log('unexpected prebattle room',rn)
        zheld=not zheld
        combo(ipc,{'z':zheld},wait=True)
        time.sleep(.025)
        if time.time()-start>180:raise TimeoutError('f_phrase advance timeout')
    log('entered room_floweyx; starting scan/chase loop')
    # neutralize z before battle control
    combo(ipc,{},wait=True)
    zheld=False
    mode='intro';lastroom='room_floweyx';lastchange=time.time()
    while time.time()-start<1500:
        now=time.time()
        cmds=['scan']
        if now-lastassist>.45:
            cmds += ['set my_inv 999','set my_hp 50']
            lastassist=now
        if now-laststat>2:
            cmds += ['get floweyhp','get battlephase','get soul_rescue','get my_hp','get my_inv']
            laststat=now
        wantz=False
        if objs:
            heart=objs.get(HEART)
            targetname=None;target=None
            for nm in ACTS:
                if nm in objs:
                    targetname=nm;target=objs[nm];break
            if heart:
                hx,hy=heart
                if target:
                    tx,ty=target
                else:
                    tx,ty=(314,422)
                    targetname='home'
                newheld,dx,dy=desire(hx,hy,tx,ty)
                held=newheld
                dist2=dx*dx+dy*dy
                if targetname not in (None,'home') and dist2<32*32 and zcool<=0:
                    wantz=True
            else:
                held={}
        # Occasionally edge z during writer/cutscene phases; harmless in bullets and needed after final hit.
        if zcool>0:zcool-=1
        if not objs or (not any(a in objs for a in ACTS)):
            wantz=True
        if wantz and not zheld:
            zheld=True;zcool=1
        elif zheld:
            # release on the next command edge
            zheld=False
        keys=dict(held)
        if zheld:keys['z']=True
        try:
            combo(ipc,keys,cmds,wait=True,timeout=3)
        except Exception as e:
            log('combo error',repr(e))
            try:
                drv.attach();ipc=drv.env.ipc
            except Exception as ee:
                log('reattach failed',repr(ee));time.sleep(1)
            continue
        scan_count+=1
        time.sleep(.055)
        objs,vals=latest_scan(ipc)
        s=drv.st();rn=s.get('room_name')
        if rn!=lastroom:
            log('ROOM CHANGE',lastroom,'->',rn,'frame',s.get('frame'))
            lastroom=rn;lastchange=time.time()
            if rn!='room_floweyx':
                log('leaving flowey battle room; exiting controller')
                break
        if now-laststat<.1 or scan_count%25==0:
            actpresent=[a for a in ACTS if a in objs]
            hp=vals.get('floweyhp');bp=vals.get('battlephase');sr=vals.get('soul_rescue')
            heart=objs.get(HEART)
            log('t',round(now-start,1),'frame',s.get('frame'),'hp',hp,'bp',bp,'sr',sr,'acts',actpresent,'heart',heart,'nobj',len(objs))
        # victory/terminal condition: FFFFFF F cleared means final sequence completed even before room transition
        try:
            ini=open(r'C:\Users\Administrator\AppData\Local\UNDERTALE\undertale.ini',errors='ignore').read()
            if '[FFFFF]' in ini and re.search(r'\nF="?0(?:\.0+)?"?',ini) and 'E="1.000000"' in ini:
                log('FFFFF E=1/F=0 observed; flowey fight complete')
                break
        except Exception:pass
    try:
        combo(ipc,{},wait=True,timeout=2)
    except Exception:pass
    log('controller done; state',drv.st().get('room_name'),drv.st().get('frame'),'elapsed',round(time.time()-start,1))

if __name__=='__main__':
    try:main()
    except Exception:
        log('FATAL')
        log(traceback.format_exc())
        try:combo(drv.env.ipc,{},wait=False)
        except Exception:pass
        raise
