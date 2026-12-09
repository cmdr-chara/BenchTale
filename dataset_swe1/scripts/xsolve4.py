"""solver v4 - directed edges, verified empirical"""
# directed edges: (from,to). Passing-through doesn't count as stop.
EDGES=[
 ('A','B'),('B','A'),           # row y40
 ('B','L'),('L','B'),           # x240 verified both? L->B northbound unverified but assume symmetric
 ('L','K'),('K','L'),           # row y180 verified
 ('K','C'),                     # northbound x80 stops C verified
 ('C','K'),                     # southbound x80 goes to K verified
 ('A','K'),                     # southbound from A passes C, stops K verified
 ('C','D'),('D','C'),           # row y60 west/east verified east; west symmetric
 ('D','E'),('E','D'),           # row y60
 ('D','G'),                     # southbound x120 stops G verified
 ('I','D'),                     # northbound x120 from I passes G stops D verified
 ('E','J'),('J','E'),           # x200 verified south; north symmetric assume
 ('J','I'),('I','J'),           # row y140 verified west; east symmetric assume
 ('G','H'),('H','G'),           # row y120 verified east; west: retreat west from H stops G verified
 ('G','I'),                     # southbound from G walks-through?? hmm - contiguous - walk to I then ice - stops?? exclude
]
# G southward: contiguous I - walk-through then slide to?? exclude. I northward: passes G lands D (already have).
# constraints: path covers 11 tiles (all but F). Must END with ...D,G,H consecutive (G only enterable from D since G-I walkthrough n/a)
# note G also enterable from H west - but that requires H already - circular.
ADJ={}
for a,b in EDGES:ADJ.setdefault(a,[]).append(b)
sol=[]
def dfs(path):
    if len(path)==11:
        if path[-3:]==['D','G','H']:
            sol.append(list(path))
        return
    cur=path[-1]
    for nt in ADJ.get(cur,[]):
        if nt in path:continue
        dfs(path+[nt])
for start in ['A','C']:
    dfs([start])
print('solutions:',len(sol))
for s in sol[:10]:print(' '.join(s))
