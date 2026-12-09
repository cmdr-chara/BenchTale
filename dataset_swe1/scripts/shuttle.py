import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv,numpy as np

def scan():
    obs=drv.env._obs(drv.env.ipc.wait_state(timeout=5))
    sc=np.ascontiguousarray(obs['screen'])
    r=sc[:,:,0].astype(int);g=sc[:,:,1].astype(int);b=sc[:,:,2].astype(int)
    skin=(r>200)&(g>170)&(g<235)&(b<130)&(r-g>10)&(r-g<80)
    ys,xs=np.nonzero(skin)
    pp=(float(xs.mean()),float(ys.mean())) if len(xs) else (None,None)
    grn=(g>120)&(r<110)&(b<110)&(g-r>50)
    ys2,xs2=np.nonzero(grn)
    clusters=[]
    for x,y in zip(xs2,ys2):
        for c in clusters:
            if abs(x-c[0])<25 and abs(y-c[1])<25:
                c[0]=(c[0]*c[2]+x)/(c[2]+1);c[1]=(c[1]*c[2]+y)/(c[2]+1);c[2]+=1
                break
        else:
            clusters.append([x,y,1])
    cl=[(round(c[0]),round(c[1]),c[2]) for c in clusters if c[2]>30]
    return pp,cl

def pickup():
    """servo to nearest patch seed and z-pick. returns True if seed count in patch drops."""
    for it in range(40):
        if drv.ib():drv.flee()
        pp,cl=scan()
        targets=[c for c in cl if c[0]>100 and c[1]>100]  # patch seeds (not carried near player, not floating west)
        # note: carried seed appears near player; patch seeds are static. can't easily distinguish.
        # use count heuristic: count totals
        if pp[0] is None or not targets:
            time.sleep(0.2);continue
        t=min(targets,key=lambda c:(c[0]-pp[0])**2+(c[1]-pp[1])**2)
        dx=t[0]-pp[0];dy=t[1]-pp[1]
        if abs(dx)<26 and abs(dy)<26:
            f='right' if abs(dx)>abs(dy) and dx>0 else 'left' if abs(dx)>abs(dy) else 'down' if dy>0 else 'up'
            drv.osk(f,0.05)
            n0=len(targets)
            drv.tap('z',0.3)
            time.sleep(0.5)
            pp2,cl2=scan()
            t2=[c for c in cl2 if c[0]>100 and c[1]>100]
            # success if nearest target gone or count decreased
            gone=not any(abs(c[0]-t[0])<20 and abs(c[1]-t[1])<20 for c in t2)
            if gone:
                return True
            drv.osk(f,0.12)
        else:
            if abs(dx)>=abs(dy):drv.osk('right' if dx>0 else 'left',0.22)
            else:drv.osk('down' if dy>0 else 'up',0.22)
    return False

def throw_west():
    """walk to corridor west edge and throw west. returns nothing."""
    drv.steer(340,300,maxit=45)
    drv.steer(288,250,maxit=45)
    drv.steer(285,232,maxit=40)
    # push to edge
    drv.osk('left',0.5)
    drv.osk('left',0.06)
    drv.tap('z',0.3)
    time.sleep(1.2)
