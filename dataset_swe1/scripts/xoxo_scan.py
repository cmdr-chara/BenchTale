"""Registration-based tile state scanning.
Reference: statecheck.png with camera calibration player state(37,190)->screen(95,400), scale2.
Tiles fixed in world; FFT cross-correlation of saturated masks gives camera shift.
scan_state(scr) -> dict tile_index -> 'B'/'R'/'G'/'?'"""
import numpy as np
from PIL import Image
from numpy.fft import fft2, ifft2

TILES=[(79,40),(79,60),(159,100),(159,120),(119,120),(119,140),(239,40),(119,60),(199,60),(199,140),(79,180),(239,180)]

def _masks(scr):
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    blue=(b==255)&(r==0)&(g==0)
    red=(r>200)&(g<80)&(b<80)
    green=(g>150)&(r<100)&(b<100)
    return blue,red,green

# reference: tile screen positions when camera at calibration point
# calibration: screen = state*2 + (21,20) (from statecheck.png)
def tile_scr_positions():
    return [((tx*2+21),(ty*2+20)) for tx,ty in TILES]

_ref=None
def reference():
    global _ref
    if _ref is None:
        scr=np.array(Image.open('runs/devin_swe1/statecheck.png').convert('RGB'))
        _ref=scr
    return _ref

def camera_shift(scr):
    """compute integer shift of current camera vs reference camera, in screen px.
    Uses ice texture correlation (full grayscale), since tiles may change color."""
    ref=reference()
    a=ref[:,:,0].astype(float)-ref[:,:,0].mean()
    b=scr[:,:,0].astype(float)-scr[:,:,0].mean()
    fa=fft2(a);fb=fft2(b)
    conv=np.real(ifft2(fb*np.conj(fa)))
    # conv[dy,dx] peak: shift
    idx=np.unravel_index(np.argmax(conv),conv.shape)
    dy,dx=idx
    H,W=conv.shape
    if dy>H//2:dy-=H
    if dx>W//2:dx-=W
    return dx,dy,conv[idx]

def scan_state(scr,verbose=False):
    dx,dy,peak=camera_shift(scr)
    blue,red,green=_masks(scr)
    out={}
    for i,(sx,sy) in enumerate(tile_scr_positions()):
        cx,cy=sx+dx,sy+dy
        x0,x1=int(cx-18),int(cx+18)
        y0,y1=int(cy-18),int(cy+18)
        if x0<0 or y0<0 or x1>640 or y1>480:
            out[i]='?';continue
        nb=blue[y0:y1,x0:x1].sum()
        nr=red[y0:y1,x0:x1].sum()
        ng=green[y0:y1,x0:x1].sum()
        m=max(nb,nr,ng)
        if m<8:out[i]='.'
        elif m==nb:out[i]='B'
        elif m==nr:out[i]='R'
        else:out[i]='G'
        if verbose:print(i,TILES[i],'at',cx,cy,'brg',nb,nr,ng,out[i])
    return out

if __name__=='__main__':
    scr=reference()
    print('self-test shift',camera_shift(scr))
    print(scan_state(scr,verbose=True))
