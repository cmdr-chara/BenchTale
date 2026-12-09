import sys,time
sys.path.insert(0,'runs/devin_swe1')
import litectl as L

def nav(tx,ty,tol=3,timeout=12,log=False):
    t0=time.time();last=None;still=0
    while time.time()-t0<timeout:
        s=L.st();p=(s.get('px'),s.get('py'))
        if p[0] is None:time.sleep(.04);continue
        x,y=p
        if abs(x-tx)<=tol and abs(y-ty)<=tol:return True,p,s.get('room_name')
        keys=[]
        if x<tx-tol:keys.append('right')
        elif x>tx+tol:keys.append('left')
        if y<ty-tol:keys.append('down')
        elif y>ty+tol:keys.append('up')
        if keys:L.hold(keys,0.075)
        else:return True,p,s.get('room_name')
        p2=(L.st().get('px'),L.st().get('py'))
        if p2==p:
            still+=1
            if still>=4:
                # bounded perpendicular wiggle, alternating sides
                perp=['down','up'] if any(k in keys for k in ('left','right')) else ['right','left']
                L.hold([perp[(still//4)%2]]+keys,0.09)
        else:still=0
        last=p2
    return False,(L.st().get('px'),L.st().get('py')),L.st().get('room_name')

def zedge(n=1,delay=.22):
    for _ in range(n):L.tap('z',delay)

def msgtail():
    return (L.st().get('msg') or '')
