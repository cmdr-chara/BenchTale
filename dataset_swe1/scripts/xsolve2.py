"""exact-cover solver on the EMPIRICAL graph.
edges from measurements. tiles flip on slide-stop. walking-through merged pads doesn't count as edge stop.
Start: entries from west snow at py26(rowA/B lane), py44(row y60 lane), py83(row y100/F lane).
End constraint: after all 12 flipped, must reach west snow then enter py83 -> F -> east. 
Simplify: search sequences ending at F; F must be last since it's only reachable from west snow entry.
Alternative simpler model: F is entered as the FINAL move from west-snow. So search: flip 11 tiles (all but F),
end at a node where westward retreat to snow doesn't pass any tile (or passes only tiles... no - passing = stopping = reflip).
Retreat-to-snow rule: sliding west along current row lane hits first tile west; safe only if NO tile west of position in that row band.
Simplest safe retreats: end at x80-column tile (A or C) -> west lane clear to snow. OR end at x120 with nothing west in row.
"""
import itertools
tiles=['A','B','C','D','E','G','H','I','J','K','L']  # 11, F excluded (final)
# empirical edges (undirected unless noted) - nodes are tiles; traversing flips destination
E={
 'A':['B'],
 'B':['A','L'],
 'L':['B','K'],
 'K':['L','C'],
 'C':['K','D'],     # north from K stops C; east from C hits D. south from C -> K assumed
 'D':['C','E','G'], # south from D stops G (verified)
 'E':['D','J'],
 'J':['E','I'],
 'I':['J','D'],     # north from I passes G, stops D (verified) - lands ON D though - hmm - that's a flip of D
 'G':['D','H'],
 'H':['G'],
}
# note: moving to a tile flips it. Start positions: enter py26 -> A; py44 -> C (x80 first stop row60)
# find Hamiltonian path over 11 tiles ending at A or C (safe snow retreat) - or ending anywhere reachable->snow safe
def solve():
    # dfs exact cover
    best=[]
    def dfs(path):
        if len(path)==11:
            end=path[-1]
            if end in('A','C'):
                best.append(list(path))
            return
        cur=path[-1] if path else None
        for nt in (E.get(cur,[]) if cur else ['A','C']):
            if nt in path:continue
            dfs(path+[nt])
    for start in ['A','C']:
        dfs([start])
    return best
sol=solve()
print('solutions ending A/C:',len(sol))
for s in sol[:6]:print(' '.join(s))
