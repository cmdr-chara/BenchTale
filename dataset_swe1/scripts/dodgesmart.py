"""Velocity-tracking screen-space bullet dodger for the Dogi fight.

Tracks white threat blobs across frames, predicts positions, repels with
prediction. Blue bullets freeze movement unless a white hit is imminent.
"""
import numpy as np

def find_box(arr):
    R,G,B=arr[:,:,0].astype(int),arr[:,:,1].astype(int),arr[:,:,2].astype(int)
    white=(R>225)&(G>225)&(B>225)
    H,W=R.shape
    band=np.zeros((H,W),bool);band[200:430,100:560]=True
    w=white&band
    rowc=w.sum(axis=1)
    rows=np.nonzero(rowc>120)[0]
    colc=w.sum(axis=0)
    cols=np.nonzero(colc>60)[0]
    if len(rows)<2 or len(cols)<2:return None
    top,bot=int(rows.min()),int(rows.max())
    left,right=int(cols.min()),int(cols.max())
    if bot-top<40 or right-left<60:return None
    return (left,right,top,bot)

def cluster(points,cell=7):
    """Cluster a boolean mask into blob centroids using grid occupancy + flood fill."""
    if points.sum()==0:return []
    ys,xs=np.nonzero(points)
    pts=set(zip((xs//cell).tolist(),(ys//cell).tolist()))
    seen=set();blobs=[]
    for p in pts:
        if p in seen:continue
        stack=[p];comp=[]
        seen.add(p)
        while stack:
            cx,cy=stack.pop()
            comp.append((cx,cy))
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    q=(cx+dx,cy+dy)
                    if q in pts and q not in seen:
                        seen.add(q);stack.append(q)
        # centroid in pixel coords: average member cell centers weighted by actual pixels
        blobs.append(comp)
    # convert to pixel centroids
    out=[]
    ys,xs=np.nonzero(points)
    for comp in blobs:
        cells=set(comp)
        sel=[i for i in range(len(xs)) if (int(xs[i])//cell,int(ys[i])//cell) in cells]
        if not sel:continue
        cx=float(xs[sel].mean());cy=float(ys[sel].mean())
        out.append({'x':cx,'y':cy,'n':len(sel)})
    return out

def analyze(screen):
    arr=np.asarray(screen)
    box=find_box(arr)
    if box is None:return None
    left,right,top,bot=box
    R,G,B=arr[:,:,0].astype(int),arr[:,:,1].astype(int),arr[:,:,2].astype(int)
    H,W=R.shape
    interior=np.zeros((H,W),bool)
    interior[top+5:bot-4,left+5:right-4]=True
    red=(R>180)&(G<80)&(B<80)&interior
    ys,xs=np.nonzero(red)
    soul=None
    if len(xs)>0:soul=(float(xs.mean()),float(ys.mean()))
    blue=(B>180)&(G>110)&(G<210)&(R<90)&interior
    white=(R>225)&(G>225)&(B>225)&interior
    return {'soul':soul,'blue':blue,'white':white,'shape':(H,W),'box':box,
            'blobs':cluster(white)}

class Tracker:
    def __init__(self):
        self.prev=None  # list of blob dicts with x,y
        self.vel={}     # id-> velocity
    def update(self,blobs):
        # match by nearest centroid
        out=[]
        if self.prev is None:
            for b in blobs:
                out.append(dict(b,vx=0.0,vy=0.0))
        else:
            used=set()
            for b in blobs:
                best=None;bd=1e9
                for j,p in enumerate(self.prev):
                    if j in used:continue
                    d=(b['x']-p['x'])**2+(b['y']-p['y'])**2
                    if d<bd:bd=d;best=j
                if best is not None and bd<40**2:
                    used.add(best)
                    p=self.prev[best]
                    # frames elapsed ~3 per step
                    vx=(b['x']-p['x'])/3.0;vy=(b['y']-p['y'])/3.0
                    out.append(dict(b,vx=vx,vy=vy))
                else:
                    out.append(dict(b,vx=0.0,vy=0.0))
        self.prev=[dict(x=b['x'],y=b['y']) for b in blobs]
        return out

def decide_smart(screen,tracker,verbose=False):
    a=analyze(screen)
    if a is None:return {},'nobox',None
    if a['soul'] is None:return {},'nosoul',a
    sx,sy=a['soul']
    left,right,top,bot=a['box']
    blobs=tracker.update(a['blobs'])
    # blue proximity (pixel-level, no velocity)
    yy,xx=np.mgrid[0:a['shape'][0],0:a['shape'][1]]
    d2=(xx-sx)**2+(yy-sy)**2
    nblue=int((a['blue']&(d2<26**2)).sum())
    # threat evaluation over candidate moves (8-way + stay), speed ~3.2 px/frame diag~2.3
    SPD=3.2;DSPD=2.3
    best=None
    for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
        step=SPD if not(dx and dy) else DSPD
        mx,my=dx*step*3,dy*step*3  # position after this 3-frame hold
        nx,ny=sx+mx,sy+my
        # wall penalty
        risk=0.0
        if nx<left+12 or nx>right-12 or ny<top+12 or ny>bot-12:risk+=40
        for b in blobs:
            # predict blob center over next 3-24 frames; axes fast, hearts slow
            mind=1e9
            for h in (3,8,14,20,26):
                px=b['x']+b['vx']*h;py=b['y']+b['vy']*h
                d=((nx-px)**2+(ny-py)**2)**0.5
                mind=min(mind,d)
            # big blobs (axes, dogs) need wide clearance; small hearts less
            clear=38 if b['n']<60 else 55
            if mind<clear:risk+=(clear-mind)*3.0
            if mind<clear*0.6:risk+=150
        # blue risk for moving directions
        if (dx or dy) and nblue>0:
            risk+=60*nblue/10.0
        # slight centering preference
        cx,cy=(left+right)/2,(top+bot)/2
        risk+=abs(nx-cx)*0.02+abs(ny-cy)*0.02
        if dx==0 and dy==0:risk-=2.0
        if best is None or risk<best[0]:best=(risk,dx,dy)
    _,dx,dy=best
    keys={}
    if dx>0:keys['right']=True
    elif dx<0:keys['left']=True
    if dy>0:keys['down']=True
    elif dy<0:keys['up']=True
    why='freeze-blue' if (nblue>0 and not keys) else ('home' if not keys else 'move')
    return keys,why,a
