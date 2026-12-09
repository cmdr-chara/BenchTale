"""Self-calibrating tile scanner: finds all tile-colored clusters (blue X / red O / green tri),
fits camera offset by matching cluster lattice to known tile positions. Robust per-screenshot."""
import numpy as np
from PIL import Image

TILES=[(79,22),(79,44),(150,84),(159,102),(119,102),(119,122),(239,27),(120,46),(200,46),(199,126),(79,162),(239,162)]

def color_clusters(scr):
    """find clusters of tile colors in screen space. returns list of (sx,sy,color) centroids"""
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    masks={
      'B':(b>200)&(r<100)&(g<100),
      'R':(r>180)&(g<90)&(b<90),
      'G':(g>150)&(r<110)&(b<110),
    }
    out=[]
    for col,m in masks.items():
        ys,xs=np.nonzero(m)
        if len(xs)==0:continue
        # grid clustering at 30px cells
        pts=np.stack([xs,ys],1)
        used=np.zeros(len(pts),bool)
        for i in range(len(pts)):
            if used[i]:continue
            # flood: gather pts within 30px
            sel=[i]
            acc=[pts[i]]
            used[i]=True
            changed=True
            while changed:
                changed=False
                c=np.mean(acc,0)
                for j in range(len(pts)):
                    if used[j]:continue
                    if np.abs(pts[j][0]-c[0])<30 and np.abs(pts[j][1]-c[1])<30:
                        used[j]=True;acc.append(pts[j]);changed=True
            acc=np.array(acc)
            if len(acc)>30:
                out.append((acc[:,0].mean(),acc[:,1].mean(),col,len(acc)))
    return out

def scan(scr):
    """returns dict tile->color and offset. fits offset by brute force over plausible camera offsets"""
    clus=color_clusters(scr)
    if len(clus)<2:return {},[],0
    # screen = state*2 + off. brute force off over range -100..100 step 2 maximizing matches
    best=None
    for ox in range(-120,121,2):
        for oy in range(-120,121,2):
            score=0;match={}
            used=set()
            for ti,(tx,ty) in enumerate(TILES):
                sx=tx*2+ox;sy=ty*2+oy
                for ci,(cx,cy,col,n) in enumerate(clus):
                    if ci in used:continue
                    if abs(cx-sx)<16 and abs(cy-sy)<16:
                        score+=n;match[ti]=ci;used.add(ci);break
            if best is None or score>best[0]:
                best=(score,ox,oy,match)
    score,ox,oy,match=best
    out={}
    for ti,ci in match.items():
        out[ti]=clus[ci][2]
    return out,clus,(ox,oy)

if __name__=='__main__':
    import sys
    scr=np.array(Image.open(sys.argv[1]).convert('RGB'))
    out,clus,off=scan(scr)
    print('offset',off,'nclusters',len(clus))
    print('tiles:',''.join(out.get(i,'.') for i in range(12)))
    for i in range(12):
        if i in out:print(f'  t{i}{TILES[i]} {out[i]}')
