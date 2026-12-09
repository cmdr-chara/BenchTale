"""Calibrated tile-state reader: given screenshot + player state pos, read all 12 tile states.
Camera offset computed from player sprite position in screen vs state coords."""
import numpy as np
from PIL import Image

# corrected tile centers (empirically validated)
TILES=[(79,22),(79,44),(150,84),(159,102),(119,102),(119,122),(239,27),(120,46),(200,46),(199,126),(79,162),(239,162)]

def find_player(scr):
    """find frisk sprite - purple shirt (128,96-ish colors). return screen center px"""
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    # purple/magenta shirt: high red+blue, low green
    purple=(r>180)&(b>180)&(g<80)
    ys,xs=np.nonzero(purple)
    if len(xs)<10:return None
    return xs.mean(),ys.mean()

def scan(scr,player_state,player_offset=(8,13)):
    """player_offset: sprite anchor vs logical pos in game px (screen = state*2+off*2+camera)"""
    pp=find_player(scr)
    if pp is None:return None,'no player'
    px,py=player_state
    # screen = (state+off)*2 + cam  => cam = pp - (state+off)*2
    camx=pp[0]-(px+player_offset[0])*2
    camy=pp[1]-(py+player_offset[1])*2
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    blue=(b>200)&(r<100)&(g<100)
    red=(r>180)&(g<90)&(b<90)
    green=(g>150)&(r<110)&(b<110)
    out={}
    for i,(tx,ty) in enumerate(TILES):
        sx=int(tx*2+camx);sy=int(ty*2+camy)
        x0,x1=sx-20,sx+20;y0,y1=sy-20,sy+20
        if x0<0 or y0<0 or x1>640 or y1>480:
            out[i]='?';continue
        nb=blue[y0:y1,x0:x1].sum();nr=red[y0:y1,x0:x1].sum();ng=green[y0:y1,x0:x1].sum()
        m=max(nb,nr,ng)
        if m<25:out[i]='?'
        elif m==nb:out[i]='B'
        elif m==nr:out[i]='R'
        else:out[i]='G'
    return out,(camx,camy)

if __name__=='__main__':
    import sys,json
    fn=sys.argv[1];px=int(sys.argv[2]);py=int(sys.argv[3])
    scr=np.array(Image.open(fn).convert('RGB'))
    out,cam=scan(scr,(px,py))
    print('cam',cam)
    print(''.join(out.get(i,'?') for i in range(12)))
    for i in range(12):print(f'  t{i} {TILES[i]} {out.get(i)}')
