"""solver v6 - SNOW as hub. safe retreats: slide west along current row-lane reaches snow iff no UNFLIPPED tile west... 
simplify: retreating west stops at first tile west in row-band. safe iff NO tile at all west of current pos in that row band.
Safe-retreat tiles (no tiles westward in their rows): A,C(row y60 west of x80 nothing),I(row140 west nothing),K(row180 west nothing),G(row120 west nothing)
Entries from snow: py26->A, py44->C, py123->I(row140 first stop x120), py163->K(row180 first x80), py83->F
Moves cost nothing extra. model state = (position_node, frozenset flipped). search any sequence covering all 11 ending H, with G 2nd-to-last."""
import sys
sys.setrecursionlimit(100000)
ADJ={
 'A':['B'], 'B':['A','L'], 'L':['B','K'], 'K':['L','C'],
 'C':['K','D'], 'D':['C','E','G'], 'E':['D','J'], 'J':['E','I'],
 'I':['J','D'], 'G':['D','H'], 'H':['G'],
}
SAFE_RETREAT={'A','C','I','K','G'}
ENTRY={'A','C','I','K'}  # F excluded - exit only
# from a safe-retreat tile you can go to snow, then re-enter ANY entry tile (costs a flip of that entry tile)
solutions=[]
def dfs(pos,flipped,path):
    if len(flipped)==11:
        if path[-1]=='H' and len(path)>=2 and path[-2]=='G':
            solutions.append(list(path))
        return
    opts=[]
    # slide moves
    for nt in ADJ.get(pos,[]):
        if nt not in flipped:opts.append(('slide',nt))
    # retreat+reenter (only if current pos is safe-retreat tile and it is flipped already)
    if pos in SAFE_RETREAT:
        for ent in ENTRY:
            if ent not in flipped:opts.append(('entry',ent))
    for kind,nt in opts:
        dfs(nt,flipped|{nt},path+[nt])
# start entries
for st in ENTRY:
    dfs(st,{st},['snow',st])
print('solutions:',len(solutions))
for s in solutions[:5]:
    print(' '.join(s))
