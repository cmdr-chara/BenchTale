import sys,time,os
sys.path.insert(0,os.path.abspath('env'));sys.path.insert(0,'runs/devin_swe1')
import drv,hotnav,rlib
from undertale_bench.ipc import _os_key,_focus_game
from undertale_bench.window import find_window,grab
from PIL import Image
import numpy as np

def log(*a):print(*a,flush=True)
def detect_blue_screen():
    w=find_window()
    if not w:return []
    im=np.asarray(Image.fromarray(grab(w[1])).convert('RGB'))
    mask=(im[:,:,2]>150)&(im[:,:,1]>80)&(im[:,:,0]<100)
    counts=mask[40:330,:].sum(axis=0)
    xs=np.where(counts>25)[0]
    groups=[]
    if len(xs):
        st=pr=int(xs[0])
        for xx in xs[1:]:
            x=int(xx)
            if x>pr+2:
                groups.append((st,pr,int(counts[st:pr+1].max())));st=x
            pr=x
        groups.append((st,pr,int(counts[st:pr+1].max())))
    return [((a+b)/2,(a+b)/2,b-a+1,n) for a,b,n in groups]

def setmove(right,updown=0):
    _os_key('right',bool(right))
    _os_key('left',False)
    _os_key('up',updown<0)
    _os_key('down',updown>0)
def stopmove():
    for k in ('left','right','up','down'):_os_key(k,False)

def cross_to(target_x,maxt=18,tag='bluezone'):
    """Reactive blue-laser crossing. Freeze before blue beams; resume once behind them."""
    drv.attach();_focus_game();stopmove()
    t0=time.time();lastdet=None;lastt=0;held=False;lastlog=0
    while time.time()-t0<maxt:
        s=drv.st()
        if s.get('room_name')!='room_fire_lasers1':stopmove();return ('room',s.get('room_name'),drv.pos())
        if s.get('in_battle'):
            stopmove();log(tag,'battle hp',s.get('hp'));rlib.flee2();log(tag,'fled hp',drv.st().get('hp'));continue
        if s.get('dialogue') or s.get('choicer'):
            stopmove();held=False
            _os_key('z',True);time.sleep(.07);_os_key('z',False);time.sleep(.5)
            continue
        p=drv.pos()
        if p[0] is None:time.sleep(.02);continue
        if p[0]>=target_x:
            stopmove();return ('ok',s.get('room_name'),p)
        dets=detect_blue_screen()
        now=time.time()
        # player stays near screen x320 in the camera-follow region. Beam rel in world px.
        rels=[]
        for cx,a,w,n in dets:
            if 40<=cx<=620:
                rels.append((cx-320)/2.0)
        # choose nearest blue beam ahead/around us; ignore tiny noise by count already filtered
        danger=False;nearest=None
        if rels:
            # any beam inside/near the approach envelope means freeze. Behind by >10 world px is safe.
            nearest=min(rels,key=lambda r:abs(r))
            for r in rels:
                if -12<r<48:
                    danger=True
        # vertical correction only when not frozen; corridor row is y102.
        ud=0
        if p[1] is not None:
            if p[1]<99:ud=1
            elif p[1]>105:ud=-1
        if danger:
            if held:stopmove();held=False
        else:
            setmove(True,ud);held=True
        if now-lastlog>.25:
            log(tag,'pos',p,'rels',[round(x,1) for x in rels],'near',None if nearest is None else round(nearest,1),'danger',danger,'hp',s.get('hp'))
            lastlog=now
        time.sleep(.022)
    stopmove();return ('timeout',drv.st().get('room_name'),drv.pos())
if __name__=='__main__':
    print(cross_to(500,tag='blue1'))
    stopmove()
    drv.shot('runs/devin_swe1/laser_blue1_end.png')
    log('FINAL',drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'),'plot',drv.st().get('plot'))
