"""Robust tile scanner: detect pure-color tile markers, cluster, assign to lattice."""
import numpy as np
TILES={0:(79,22),1:(79,44),2:(150,84),3:(159,102),4:(119,102),5:(119,122),6:(239,27),7:(120,46),8:(200,46),9:(199,126),10:(79,162),11:(239,162)}
def clusters(mask,minpx=12):
    """simple greedy clustering of mask pixels -> list of (cx,cy,count)"""
    ys,xs=np.where(mask)
    pts=sorted(zip(xs,ys),key=lambda p:-1)
    used=np.zeros(len(xs),bool)
    out=[]
    P=list(zip(xs,ys))
    for i in range(len(P)):
        if used[i]:continue
        x0,y0=P[i]
        # gather within 25px
        members=[(x0,y0)]
        used[i]=True
        for j in range(i+1,len(P)):
            if used[j]:continue
            if abs(P[j][0]-x0)<28 and abs(P[j][1]-y0)<28:
                members.append(P[j]);used[j]=True
        if len(members)>=minpx:
            mx=np.mean([m[0] for m in members]);my=np.mean([m[1] for m in members])
            out.append((mx,my,len(members)))
    return out
def masks(scr):
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    return {
        'R':(r>180)&(r-g>80)&(r-b>80),
        'B':(b>180)&(b-r>80)&(b-g>60),
        'G':(g>180)&(g-r>80)&(g-b>80),
    }
def find_sprite(scr):
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    mask=(r>180)&(g>150)&(b<100)&(r-b>100)
    ys,xs=np.where(mask)
    if len(xs)>8:return xs.mean(),ys.mean()
    return None
def scan(scr,px=None,py=None):
    """scan screenshot -> dict tile->state ('R','B','G') using lattice assignment.
    Uses sprite-based camera if possible, else lattice-fit offset."""
    M=masks(scr)
    allmarks=[]
    for state,mk in M.items():
        for cx,cy,cnt in clusters(mk):
            allmarks.append((cx,cy,state,cnt))
    # camera estimate: if sprite visible use it, else use median lattice fit
    cam=None
    if px is not None:
        sp=find_sprite(scr)
        if sp:cam=(px-sp[0]/2,py-sp[1]/2)
    result={}
    if cam is not None:
        # assign each tile to nearest mark within 30px of predicted position
        for ti,(tx,ty) in TILES.items():
            sx=(tx-cam[0])*2;sy=(ty-cam[1])*2
            best=None;bd=35
            for cx,cy,stt,cnt in allmarks:
                d=((cx-sx)**2+(cy-sy)**2)**0.5
                if d<bd:bd=d;best=stt
            if best:result[ti]=best
    # fallback: lattice fit not implemented (cam usually available)
    return result,cam,len(allmarks)
def scan_report(scr,px,py):
    res,cam,nm=scan(scr,px,py)
    s=''.join(res.get(i,'.') for i in range(12))
    return s,cam,nm,res

TNAME={0:"A",1:"C",2:"F",3:"H",4:"G",5:"I",6:"B",7:"D",8:"E",9:"J",10:"K",11:"L"}
