import sys,time,json,os
sys.path.insert(0,'env')
from undertale_bench.ipc import BridgeIPC
from undertale_bench.keys import NO_KEYS
ipc=BridgeIPC()
def keys(d):
    k=dict(NO_KEYS);k.update(d);ipc.send_keys(k)
def st():return ipc.read_state() or {}
def pos():
    s=st();return s.get('px'),s.get('py')
def hold(d,sec):
    keys({d:True});time.sleep(sec);keys({})
def nav(tx,ty,tol=4,timeout=12):
    t0=time.time();last=None;still=0
    while time.time()-t0<timeout:
        s=st();x,y=s.get('px'),s.get('py')
        if x is None:time.sleep(.05);continue
        if s.get('interact') or s.get('dialogue'):
            keys({});return False,'dialogue',(x,y)
        dx,dy=tx-x,ty-y
        if abs(dx)<=tol and abs(dy)<=tol:keys({});return True,'ok',(x,y)
        d={}
        # diagonal movement when both axes matter, otherwise dominant axis
        if abs(dx)>tol:d['right' if dx>0 else 'left']=True
        if abs(dy)>tol:d['down' if dy>0 else 'up']=True
        keys(d)
        time.sleep(.08)
        p=(x,y)
        if p==last:still+=1
        else:still=0
        last=p
        if still>18:
            keys({});return False,'stuck',(x,y)
    keys({});return False,'timeout',pos()
if __name__=='__main__':
    print('start',pos(),flush=True)
    for wp in [(179,160),(510,160),(510,143)]:
        print('nav',wp,nav(*wp),pos(),flush=True)
