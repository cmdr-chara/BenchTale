# small shared helpers for real-time overworld navigation
import time,sys
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
import drv,qflee
from undertale_bench.ipc import _os_key,_focus_game

def key(k,d):_focus_game();_os_key(k,d)
def rel():
    for k in ('left','right','up','down'):key(k,False)
def tapz(wait=.25):
    key('z',True);time.sleep(.075);key('z',False);time.sleep(wait)
def holdmap(dx,dy):
    key('left',dx<0);key('right',dx>0);key('up',dy<0);key('down',dy>0)
def goto(tx,ty,tol=5,timeout=12,zdialog=True,logtag='nav'):
    t0=time.time();last=None
    while time.time()-t0<timeout:
        s=drv.st()
        if s.get('in_battle'):
            rel();qflee.flee();continue
        x,y=drv.pos()
        if x is None:time.sleep(.08);continue
        if s.get('room_name')!='room_fire_hotelfront_1' and logtag.startswith('hf1'):return 'roomchange'
        if abs(x-tx)<=tol and abs(y-ty)<=tol:rel();return True
        if s.get('mv')==0 or s.get('dialogue') or s.get('interact'):
            rel()
            if zdialog:tapz()
        else:
            dx=tx-x;dy=ty-y
            # diagonal when both useful, otherwise dominant axis
            if abs(dx)>tol and abs(dy)>tol:holdmap(1 if dx>0 else -1,1 if dy>0 else -1)
            elif abs(dx)>tol:holdmap(1 if dx>0 else -1,0)
            elif abs(dy)>tol:holdmap(0,1 if dy>0 else -1)
        time.sleep(.05)
    rel();return False
