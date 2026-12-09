from collections import deque

def move(state, whites, d):
    b=set(state)
    if d=='R': xs=[180,160,140,120]; ys=[20,40,60,80,100]; dx,dy=20,0; outer=xs; inner=ys
    elif d=='L': xs=[140,160,180,200]; ys=[20,40,60,80,100]; dx,dy=-20,0; outer=xs; inner=ys
    elif d=='U': ys=[40,60,80,100]; xs=[120,140,160,180,200]; dx,dy=0,-20; outer=ys; inner=xs
    else: ys=[80,60,40,20]; xs=[120,140,160,180,200]; dx,dy=0,20; outer=ys; inner=xs
    if d in 'RL':
        seq=[(x,y) for x in outer for y in inner]
    else:
        seq=[(x,y) for y in outer for x in inner]
    for x,y in seq:
        if (x,y) in b:
            t=(x+dx,y+dy)
            if t not in b and t not in whites:
                b.remove((x,y)); b.add(t)
    return frozenset(b)

def solve(black, whites, ammo, maxdepth=14):
    start=(frozenset(black),ammo)
    q=deque([(start,[])])
    seen={start}
    while q:
        (st,am),path=q.popleft()
        col=sorted([p for p in st if p[0]==160], key=lambda p:p[1], reverse=True)
        if len(path)>=maxdepth: continue
        if am>0:
            if not col: return path+['F']
            ns=set(st); ns.remove(col[0])
            n=(frozenset(ns),am-1)
            if n not in seen:
                seen.add(n); q.append((n,path+['F']))
        for d in 'LRUD':
            nst=move(st,whites,d)
            n=(nst,am)
            if n not in seen:
                seen.add(n); q.append((n,path+[d]))

black4=[(180,20),(140,40),(160,60),(200,60),(140,80),(180,80)]
white4={(120,20),(120,100),(200,20),(140,100),(140,60),(140,20),(180,40),(200,100),(180,100),(200,80)}
print('test4',solve(black4,white4,1,8))
black5=[(160,40),(160,80),(140,60),(160,60),(180,60),(200,60)]
white5={(120,20),(140,20),(180,20),(140,40),(180,40),(140,80),(180,80),(140,100),(180,100),(200,100)}
print('test5',solve(black5,white5,2,14))
