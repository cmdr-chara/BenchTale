"""Persistent game driver: reads python statements from drv_cmd.txt, executes, appends results to drv_out.txt."""
import sys,os,time,traceback
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
CMD='runs/devin_swe1/drv_cmd.txt'
OUT='runs/devin_swe1/drv_out.txt'
def log(s):
    with open(OUT,'a',encoding='utf-8') as f:f.write(str(s)+chr(10))
g={}
try:
    import stepper
    env,obs=stepper.connect(step_frames=2,battle_step_frames=2)
    g['env']=env
    box=[obs]
    g['box']=box
    def step(keys,n):
        box[0]=env.step({'keys':keys,'hold_frames':n})[0]
        return box[0]
    g['step']=step
    def pos():
        return box[0]['state']['px'],box[0]['state']['py']
    def room():
        return box[0]['state']['room_name']
    def st():
        return box[0]['state']
    def save(name):
        from stepper import save as sv
        return sv(box[0],name)
    def fg():
        import win32gui
        def cb(hwnd,found):
            if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
        found=[]
        win32gui.EnumWindows(cb,found)
        if found:
            try:win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
            except Exception:pass
    g.update(pos=pos,room=room,st=st,save=save,fg=fg)
    fg()
    log(f"connected pos={pos()} room={room()} frame={st()['frame']}")
except Exception as e:
    log('connect error '+repr(e))
if os.path.exists(CMD):os.remove(CMD)
log('driver ready')
while True:
    try:
        if os.path.exists(CMD):
            txt=open(CMD,encoding='utf-8').read()
            os.remove(CMD)
            for line in txt.splitlines():
                line=line.strip()
                if not line:continue
                try:
                    if line.startswith('exec:'):
                        exec(line[5:],g)
                        log('ok')
                    else:
                        r=eval(line,g)
                        log(repr(r))
                except Exception as e:
                    log('ERR '+repr(e))
        time.sleep(0.3)
    except Exception as e:
        log('LOOP ERR '+repr(e))
        time.sleep(1)
