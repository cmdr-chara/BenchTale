import time,os,json,sys
from PIL import ImageGrab
try:
 import win32gui
except Exception:win32gui=None
out='runs/devin_swe1/w8watch'
os.makedirs(out,exist_ok=True)
for f in os.listdir(out):
 try:os.remove(os.path.join(out,f))
 except:pass
bp=os.path.expandvars(r'%LOCALAPPDATA%\UNDERTALE\bench_state.json')
log=open(out+'/states.txt','w',buffering=1)
t0=time.time();n=0;last=''
while time.time()-t0<95:
    now=time.time()-t0
    try:
        d=json.load(open(bp))
        row='%.2f f%s %s %s %s hp%s plot%s cs%s mv%s battle%s soul%s,%s blt%s %s'%(now,d.get('frame'),d.get('room_name'),d.get('px'),d.get('py'),d.get('hp'),d.get('plot'),d.get('cs'),d.get('mv'),d.get('in_battle'),d.get('soul_x'),d.get('soul_y'),len(d.get('blt') or []),(d.get('blt') or [])[:6])
        if row!=last:log.write(row+'\n');last=row
    except Exception as e:pass
    # capture at roughly 6fps, alternating with state reads
    if n%3==0:
        try:
            if win32gui:
                hs=[]
                def cb(h,extra):
                    if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h)=='UNDERTALE':hs.append(h)
                win32gui.EnumWindows(cb,None)
                if hs:
                    r=win32gui.GetWindowRect(hs[0])
                    im=ImageGrab.grab(bbox=r)
                else:im=ImageGrab.grab()
            else:im=ImageGrab.grab()
            im.save(out+'/f%04d.png'%n)
        except Exception:pass
    n+=1
    time.sleep(0.035)
log.close()
