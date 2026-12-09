"""XOXO puzzle controller - Hamiltonian path execution with closed-loop verification.
Works on the driver namespace g which has: env,step,pos,room,st,save,fg,box"""
import time
import numpy as np

def settle(g,maxpoll=60):
    pm=None;stable=0
    for j in range(maxpoll):
        g['step']({},3)
        p=g['pos']()
        if g['room']()!='room_tundra_iceentrance':return p,'leave'
        if p==pm:
            stable+=1
            if stable>=2:return p,'rest'
        else:stable=0
        pm=p
    return g['pos'](),'timeout'

def scan(g):
    import tscan2
    g['fg']()
    for i in range(3):g['step']({},2)
    scr=np.array(g['box'][0]['screen'])
    s,cam,nm,res=tscan2.scan_report(scr,*g['pos']())
    return s,res

def slide(g,d):
    p0=g['pos']()
    g['step']({d:True},10)
    end,stt=settle(g)
    return p0,end,stt

def reenter(g,maxit=250):
    """from lesserdog walk east into iceentrance"""
    for i in range(maxit):
        r=g['room']()
        if r=='room_tundra_iceentrance':return True
        x,y=g['pos']()
        keys={'right':True}
        if r=='room_tundra_lesserdog':
            if y<126:keys['down']=True
            elif y>136:keys['up']=True
        g['step'](keys,6)
    return g['room']()=='room_tundra_iceentrance'

def exit_west(g,maxit=250):
    for i in range(maxit):
        if g['room']()!='room_tundra_iceentrance':return True
        x,y=g['pos']()
        keys={'left':True}
        if y<115:keys['down']=True
        elif y>130:keys['up']=True
        g['step'](keys,4)
        for j in range(3):g['step']({},2)
    return False

def restore(g):
    for i in range(120):
        if g['room']()!='room_tundra_icehole':break
        p0=g['pos']()
        g['step']({'up':True},10)
        if g['pos']()==p0:
            g['step']({'left':True},10)
            if g['pos']()==p0:g['step']({'right':True},10)

def reset_board(g):
    if g['room']()=='room_tundra_icehole':restore(g)
    if g['room']()=='room_tundra_iceentrance':exit_west(g)
    if g['room']()!='room_tundra_iceentrance':reenter(g)
    return g['room']()=='room_tundra_iceentrance'

def walk_snow(g,ty,maxit=300):
    """walk vertically on the west snow strip to target y; x stays small"""
    for i in range(maxit):
        x,y=g['pos']()
        if g['room']()!='room_tundra_iceentrance':return False,'leftroom'
        if abs(y-ty)<=1:return True,g['pos']()
        d='down' if y<ty else 'up'
        keys={d:True}
        if x>30:keys['left']=True
        g['step'](keys,2)
        g['step']({},2)
    return False,g['pos']()

# tile scanner-index to name mapping: 0=A 1=C 2=F 3=H 4=G 5=I 6=B 7=D 8=E 9=J 10=K 11=L
TNAME={0:'A',1:'C',2:'F',3:'H',4:'G',5:'I',6:'B',7:'D',8:'E',9:'J',10:'K',11:'L'}
