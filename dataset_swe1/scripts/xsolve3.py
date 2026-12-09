"""full empirical solver. edges = slide-stop connections (verified or inferred).
special: endgame fixed suffix D? no - search all, with constraint:
- final 3 tiles must be [?,G,H] where G reached FROM D south, H from G east, then walkN+east exit flips F.
- so H is last slide-stop tile, G second-to-last, and G must be entered from D (only entry).
- D must be third-to-last. F not in path (flips in exit).
Retreat/entries: py26->A(row40), py44->C(row60 first x80 stop) or py44 chain continues...
Entry slides: py26 east: stop A. py44 east: stop C. py83 east: stop F.
"""
import sys
sys.setrecursionlimit(10000)
# undirected edges except where noted (dir: southbound stops G; northbound I->D passes G landing D)
E={
 'A':['B','L'],   # hmm - A south?? column x80: A+C merged - south from A walk-through to C then ice?? unknown - assume no A-south edge; keep A-B and A-L? no - L is x240. FIX below
}
# correct empirical graph:
E={
 'A':['B'],           # row y40 only. (A/C merged column - vertical transit unknown, exclude)
 'B':['A','L'],       # row y40 + x240 south to L verified
 'L':['B','K'],       # x240 + row y180 verified
 'K':['L','C'],       # row y180 + x80 north stops C verified
 'C':['K','D'],       # x80 + row y60 east verified
 'D':['C','E','G','I'],  # row y60 east + south stops G verified + I-north lands D verified(reverse: D south passes G?? no - D south STOPS G)
 'E':['D','J'],       # row y60 + x200 south verified
 'J':['E','I'],       # x200 + row y140 west verified
 'I':['J'],           # row y140 + north passes G lands D - but that lands on D = enters D. edge I-D exists directed
 'G':['D','H'],       # south-from-D entry + row y120 east to H verified. north from G?? contiguous D?? no - G north is row y100-120 hmm x120 - no tiles - ice slide north holes
 'H':['G'],           # only G. east/south death. north walk-through (no flip)
}
# directed: I->D exists (north). D->I does NOT (south stops at G first).
# search: hamiltonian over 11 tiles ending ...D,G,H with exact order D then G then H consecutive at end
sol=[]
def dfs(path):
    if len(path)==11:
        if path[-3:]=='DGH'.split() or path[-3:]==['D','G','H']:
            sol.append(list(path))
        return
    cur=path[-1]
    for nt in E.get(cur,[]):
        if nt in path:continue
        # I->D directed allowance: if cur==I, D is allowed target
        dfs(path+[nt])
for start in ['A','C']:
    dfs([start])
print('solutions:',len(sol))
for s in sol[:8]:print(' '.join(s))
