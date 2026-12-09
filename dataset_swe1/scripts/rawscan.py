"""raw red/blue cluster scanner - reports centroids in screen coords, no lattice assignment"""
import numpy as np,sys

def clusters(scr,color):
    """color: 'red' or 'blue' - find saturated pure-color clusters"""
    a=np.asarray(scr).astype(int)
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    if color=='red':
        m=(r>150)&(g<90)&(b<90)
    elif color=='blue':
        m=(b>150)&(r<90)&(g<90)
    else:
        m=(g>150)&(r<90)&(b<90)
    # simple connected components via iterative dilation labeling
    lab=np.zeros(m.shape,int)
    cur=0
    out=[]
    ys,xs=np.nonzero(m)
    pts=set(zip(ys.tolist(),xs.tolist()))
    while pts:
        seed=pts.pop()
        stack=[seed]
        comp=[seed]
        while stack:
            y,x=stack.pop()
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    nb=(y+dy,x+dx)
                    if nb in pts:
                        pts.discard(nb)
                        stack.append(nb)
                        comp.append(nb)
        if len(comp)>=8:
            cy=sum(p[0] for p in comp)/len(comp)
            cx=sum(p[1] for p in comp)/len(comp)
            out.append((round(cx,1),round(cy,1),len(comp)))
    return sorted(out)

def report(scr):
    rc=clusters(scr,'red')
    bc=clusters(scr,'blue')
    gc=clusters(scr,'green')
    return {'red':rc,'blue':bc,'green':gc}

if __name__=='__main__':
    import stepper
    obs=stepper.load(sys.argv[1]) if len(sys.argv)>1 else None
    if obs is None:
        print('usage: rawscan.py <save>')
    else:
        scr=np.array(obs['screen'])
        import json
        print(json.dumps(report(scr)))
