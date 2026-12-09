"""Screen-space color-aware dodging v2: dynamic bullet-box detection."""
import numpy as np

def find_box(arr):
    R,G,B=arr[:,:,0].astype(int),arr[:,:,1].astype(int),arr[:,:,2].astype(int)
    white=(R>225)&(G>225)&(B>225)
    H,W=R.shape
    # scan middle band for rows/cols that are long white lines (the box border)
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

def analyze(screen):
    arr=np.asarray(screen)
    box=find_box(arr)
    if box is None:return None
    left,right,top,bot=box
    R,G,B=arr[:,:,0].astype(int),arr[:,:,1].astype(int),arr[:,:,2].astype(int)
    H,W=R.shape
    interior=np.zeros((H,W),bool)
    # exclude the border frame itself (~5px) so border pixels never count as threats
    interior[top+5:bot-4,left+5:right-4]=True
    red=(R>180)&(G<80)&(B<80)&interior
    ys,xs=np.nonzero(red)
    if len(xs)==0:return {'soul':None,'box':box}
    sx,sy=float(xs.mean()),float(ys.mean())
    blue=(B>180)&(G>110)&(G<210)&(R<90)&interior
    white=(R>225)&(G>225)&(B>225)&interior
    return {'soul':(sx,sy),'blue':blue,'white':white,'shape':(H,W),'box':box}

def decide(screen):
    a=analyze(screen)
    if a is None:return {},'nobox'
    if a.get('soul') is None:return {},'nosoul'
    sx,sy=a['soul']
    yy,xx=np.mgrid[0:a['shape'][0],0:a['shape'][1]]
    d2=(xx-sx)**2+(yy-sy)**2
    nblue=int((a['blue']&(d2<28**2)).sum())
    nwhite=int((a['white']&(d2<58**2)).sum())
    if nblue>0 and nwhite==0:
        return {},'freeze-blue'
    if nwhite==0:
        if nblue>0:return {},'freeze-blue'
        # drift to box center
        left,right,top,bot=a['box']
        hx,hy=(left+right)/2,(top+bot)/2+20
        keys={}
        if sx<hx-12:keys['right']=True
        elif sx>hx+12:keys['left']=True
        if sy<hy-12:keys['down']=True
        elif sy>hy+12:keys['up']=True
        return keys,'home'
    wm=a['white']&(d2<58**2)
    ys,xs=np.nonzero(wm)
    dx=sx-xs;dy=sy-ys
    dd=dx*dx+dy*dy+1.0
    rx=float((dx/dd).sum());ry=float((dy/dd).sum())
    keys={}
    mag=abs(rx)+abs(ry)+1e-9
    # blue-aware gating: if blue anywhere close, be conservative (small or no movement)
    if nblue>0:
        return {},'freeze-blue'
    if rx/mag>0.25:keys['right']=True
    elif rx/mag<-0.25:keys['left']=True
    if ry/mag>0.25:keys['down']=True
    elif ry/mag<-0.25:keys['up']=True
    return keys,'repel'
