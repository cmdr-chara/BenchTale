import sys,time,os
sys.path.insert(0,'runs/devin_swe1')
import litectl as L
from PIL import Image,ImageChops
import win32gui
from PIL import ImageGrab

def grab():
    hs=[]
    def cb(h,e):
        if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h)=='UNDERTALE':hs.append(h)
    win32gui.EnumWindows(cb,None)
    l,t,r,b=win32gui.GetWindowRect(hs[0])
    return ImageGrab.grab(bbox=(l,t,r,b)).convert('RGB')

def textcrop(im):
    # bottom dialogue text interior; stable when typewriter finishes
    return im.crop((45,365,600,485))

def diffscore(a,b):
    d=ImageChops.difference(a,b).convert('L')
    h=d.histogram()
    return sum(i*n for i,n in enumerate(h) if i>12)

def wait_stable(timeout=7.0):
    t0=time.time();last=None;stable=0
    while time.time()-t0<timeout:
        im=textcrop(grab())
        if last is not None:
            ds=diffscore(im,last)
            if ds<80:stable+=1
            else:stable=0
            if stable>=2:return True
        last=im
        time.sleep(0.22)
    return False

def capture_dialogue(prefix,maxpages=12):
    """assumes z just opened dialogue; captures stable pages and advances"""
    n=0
    while n<maxpages:
        wait_stable()
        L.shot(f'runs/devin_swe1/{prefix}_{n}.png')
        s=L.st();print(prefix,n,'dialog',s.get('dialogue'),'interact',s.get('interact'),flush=True)
        if not s.get('dialogue'):break
        L.tap('z',0.08)
        n+=1
        time.sleep(.15)
    return n
