import sys,time
sys.path.insert(0,'runs/devin_swe1')
import drv,numpy as np

def seeds():
    obs=drv.env._obs(drv.env.ipc.wait_state(timeout=5))
    sc=np.ascontiguousarray(obs['screen'])
    r=sc[:,:,0].astype(int);g=sc[:,:,1].astype(int);b=sc[:,:,2].astype(int)
    grn=(g>120)&(r<110)&(b<110)&(g-r>50)
    ys,xs=np.nonzero(grn)
    clusters=[]
    for x,y in zip(xs,ys):
        for c in clusters:
            if abs(x-c[0])<25 and abs(y-c[1])<25:
                c[0]=(c[0]*c[2]+x)/(c[2]+1);c[1]=(c[1]*c[2]+y)/(c[2]+1);c[2]+=1
                break
        else:
            clusters.append([x,y,1])
    return [(round(c[0]),round(c[1]),c[2]) for c in clusters if c[2]>30],sc
