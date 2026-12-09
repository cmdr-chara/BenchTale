import sys,time,json,os,datetime
sys.path.insert(0,'runs/devin_swe1')
import drv

LOG='runs/devin_swe1/friendscene_advance.log'

def log(m):
    line=datetime.datetime.now().strftime('%H:%M:%S')+' '+m
    print(line,flush=True)
    with open(LOG,'a',encoding='utf8') as f: f.write(line+'\n')

def keys(d):
    base={k:False for k in ['left','right','up','down','z','x','c','enter','shift','ctrl','f4']}
    base.update(d)
    return base

def tapz(ipc,frames=2,after=10):
    seq=ipc.send_keys(keys({'z':True}))
    ipc.wait_ack(seq,timeout=3)
    ipc.wait_frames(frames,timeout=3)
    seq=ipc.send_keys(keys({}))
    ipc.wait_ack(seq,timeout=3)
    return ipc.wait_frames(after,timeout=4)

def main():
    drv.attach()
    ipc=drv.env.ipc
    s=ipc.wait_state(timeout=5)
    log(f"start room={s.get('room_name')} bg={s.get('battlegroup')} plot={s.get('plot')} hp={s.get('hp')} kills={s.get('kills')} frame={s.get('frame')}")
    start=time.time(); lastshot=0
    for i in range(260):
        if time.time()-start>150:
            s=drv.st(); log(f'TIMEOUT_DIAG i={i} state={s}'); return 2
        try:
            s=tapz(ipc,after=8)
        except Exception as e:
            log(f'input_error {e!r}; retrying attach/read')
            try: s=drv.st()
            except Exception as e2: log(f'FATAL state read failed {e2!r}'); return 3
        if i%5==0 or s.get('room_name')!='room_battle' or s.get('battlegroup')!=100:
            log(f"i={i} room={s.get('room_name')} bg={s.get('battlegroup')} hp={s.get('hp')} mf={s.get('myfight')} nf={s.get('battlephase')} intr={s.get('interact')} frame={s.get('frame')}")
        if time.time()-lastshot>12:
            try: drv.shot(f'friendscene_live.png')
            except Exception as e: log(f'shotfail {e!r}')
            lastshot=time.time()
        if s.get('room_name')!='room_battle' or s.get('battlegroup')!=100:
            log(f'DONE_TRANSITION room={s.get("room_name")} bg={s.get("battlegroup")} plot={s.get("plot")} hp={s.get("hp")} kills={s.get("kills")}')
            try: drv.shot('friendscene_transition.png')
            except Exception: pass
            return 0
    s=drv.st(); log(f'MAXTAPS_DIAG state={s}')
    return 4
if __name__=='__main__':
    raise SystemExit(main())
