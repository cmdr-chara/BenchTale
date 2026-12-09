"""Small single-owner epilogue controller helpers. Bounded loops only."""
import sys,time
sys.path.insert(0,'env')
from undertale_bench.ipc import BridgeIPC
from undertale_bench.keys import NO_KEYS
ipc=BridgeIPC()
def keys(d):
    k=dict(NO_KEYS);k.update(d or {});ipc.send_keys(k)
def zero():keys({})
def st():return ipc.read_state() or {}
def tap(k,wait=.25,hold=.07):
    keys({k:True});time.sleep(hold);zero();time.sleep(wait)
def pos():
    s=st();return s.get('px'),s.get('py')
def nav(tx,ty,tol=4,timeout=12):
    t0=time.time();last=None;still=0
    while time.time()-t0<timeout:
        s=st();x,y=s.get('px'),s.get('py')
        if x is None:time.sleep(.05);continue
        if s.get('room_name')=='room_battle':
            zero();return False,'battle',(x,y)
        if s.get('interact') not in (0,None) or s.get('dialogue'):
            zero();return False,'dialogue',(x,y)
        dx,dy=tx-x,ty-y
        if abs(dx)<=tol and abs(dy)<=tol:
            zero();return True,'ok',(x,y)
        d={}
        if abs(dx)>tol:d['right' if dx>0 else 'left']=True
        if abs(dy)>tol:d['down' if dy>0 else 'up']=True
        keys(d);time.sleep(.07)
        p=(x,y)
        if p==last:still+=1
        else:still=0
        last=p
        if still>22:
            zero();return False,'stuck',(x,y)
    zero();return False,'timeout',pos()
def hold(d,sec):
    keys({d:True});time.sleep(sec);zero();time.sleep(.1)
def state_summary():
    s=st();return {k:s.get(k) for k in ['room_name','px','py','plot','hp','kills','interact','dialogue','mv','choicer','choice']}
