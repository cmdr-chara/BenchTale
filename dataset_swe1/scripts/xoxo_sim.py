"""Offline XOXO solver: extract terrain from screenshots, simulate slides, solve parity.
Calibration: scantest.png player state (5,100) at screen (30,230), scale 2px/state unit.
"""
import sys, json
sys.path.insert(0,'runs/devin_swe1')
import numpy as np
from PIL import Image

def loadmap(img='runs/devin_swe1/scantest.png'):
    scr=np.array(Image.open(img).convert('RGB'))
    r=scr[:,:,0].astype(int);g=scr[:,:,1].astype(int);b=scr[:,:,2].astype(int)
    pureblue=(b==255)&(r==0)&(g==0)
    obst=(abs(r-139)<15)&(abs(g-163)<15)&(abs(b-186)<15)
    dark=(r<60)&(g<60)&(b<70)&~((r==0)&(g==0)&(b==0))
    black=(r==0)&(g==0)&(b==0)
    return scr,pureblue,obst,dark,black

def scr2state(sx,sy):
    return (5+(sx-30)/2.0, 100+(sy-230)/2.0)

def state2scr(x,y):
    return ((x-5)*2+30, (y-100)*2+230)

def extract_tiles(pureblue):
    """cluster pure blue pixels; dilate by masking proximity 15px. split tall blobs into 40px tiles."""
    ys,xs=np.nonzero(pureblue)
    pts=list(zip(xs.tolist(),ys.tolist()))
    pts.sort()
    clusters=[]
    for x,y in pts:
        best=None
        for c in clusters:
            if abs(c[0]/c[2]-x)<22 and abs(c[1]/c[2]-y)<22:
                best=c;break
        if best is not None:
            best[0]+=x;best[1]+=y;best[2]+=1
            best[3]=min(best[3],x);best[4]=max(best[4],x);best[5]=min(best[5],y);best[6]=max(best[6],y)
        else:
            clusters.append([x,y,1,x,x,y,y])
    tiles=[]
    for sx_,sy_,n,x0,x1,y0,y1 in clusters:
        if n<20:continue
        h=y1-y0
        if h>55:
            # stacked tiles: split into chunks of ~40px
            ntile=round((h+8)/40)
            for i in range(ntile):
                cy=y0+20+i*40
                tiles.append(((x0+x1)//2,cy))
        else:
            tiles.append(((x0+x1)//2,(y0+y1)//2))
    out=[]
    for cx,cy in tiles:
        stx,sty=scr2state(cx,cy)
        out.append((round(stx),round(sty)))
    return sorted(set(out))

def build_grid(obst,dark,black):
    """grid cells 4 state units = 8 screen px. origin: state (0,0) at screen (-20,30) via calibration.
    produce dict cell->True if obstacle/border. Tiles and holes handled separately."""
    # state coords range guess x0-330 y0-210 -> cells x0-82 y0-52
    grid={}
    for cy in range(-5,60):
        for cx in range(-5,90):
            # cell center state coords
            stx,styc=cx*4+2,cy*4+2
            sx,sy=state2scr(stx,styc)
            sx,sy=int(sx),int(sy)
            if 0<=sx<640 and 0<=sy<480:
                blk=obst[max(0,sy-4):sy+4,max(0,sx-4):sx+4].sum()
                blk2=dark[max(0,sy-4):sy+4,max(0,sx-4):sx+4].sum()
                if blk+blk2>=8: grid[(cx,cy)]=True
    return grid

if __name__=='__main__':
    scr,pb,obst,dark,black=loadmap()
    tiles=extract_tiles(pb)
    print('tiles state coords:',tiles)
    json.dump(tiles,open('runs/devin_swe1/tiles_state.json','w'))
    grid=build_grid(obst,dark,black)
    json.dump([list(k) for k in grid],open('runs/devin_swe1/grid.json','w'))
    print('grid cells',len(grid))
    # render state-space map with tiles
    rows=[]
    for cy in range(0,52):
        row=''
        for cx in range(0,82):
            stx,sty=cx*4+2,cy*4+2
            t=any(abs(tx-stx)<5 and abs(ty-sty)<5 for tx,ty in tiles)
            if t:row+='X'
            elif grid.get((cx,cy)):row+='#'
            else:row+='.'
        rows.append(f'{cy*4:3d} '+row)
    print('    '+''.join(str((i*4//10)%10) for i in range(82)))
    print('\n'.join(rows))
