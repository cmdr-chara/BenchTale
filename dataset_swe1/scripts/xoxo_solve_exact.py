"""Exact-once solver: BFS over (node, flipmask). Tiles must each be crossed
exactly once (triangle-lock semantics). Edge cost weighted by measurement confidence."""
import json
from collections import deque

data=json.load(open('runs/devin_swe1/xoxo_clean_edges.json'))
EDGES={}
for k,v in data.items():
    ns,d=k.split('|')
    node=tuple(int(x) for x in ns.split(','))
    EDGES.setdefault(node,{})[d]=(tuple(v['end']),tuple(v['flips']),v['n'])

nodes=sorted(EDGES)
print('nodes:',len(EDGES))
# which tiles covered
allt=set()
for nd,ds in EDGES.items():
    for d,(e,f,n) in ds.items():allt.update(f)
print('tiles covered:',sorted(allt))

def solve(startnode,maxlen=200):
    # BFS state (node,mask). cost: prefer high-confidence edges
    start=(startnode,0)
    q=deque([start])
    prev={start:None}
    bestmask={}
    while q:
        st=q.popleft()
        node,mask=st
        if mask==0xFFF:
            # reconstruct
            path=[]
            s=st
            while prev[s] is not None:
                s2,d=prev[s]
                path.append((s2[0],d,s[0]))
                s=s2
            return list(reversed(path))
        depth=0
        # use popcount tiebreak: expand in order
        for d,(end,flips,n) in EDGES.get(node,{}).items():
            fm=0
            for t in flips:fm|=1<<t
            if fm & mask:continue  # exact-once: never reflip
            nm=mask|fm
            ns=(end,nm)
            if ns in prev:continue
            prev[ns]=(st,d)
            q.append(ns)
    return None

# entry node: where do we start? after walk-in at y164 lane -> first slide right.
# candidate entry nodes on west edge reachable without flips: x24/36 columns.
# try several plausible entry nodes
for entry in [(24,168),(36,168),(24,96),(36,120),(24,120)]:
    if entry not in EDGES:
        print(entry,'not a node');continue
    sol=solve(entry)
    if sol:
        print(f'entry {entry}: solution len {len(sol)}')
        json.dump({'start':entry,'plan':[(list(a),d,list(c)) for a,d,c in sol]},open('runs/devin_swe1/xoxo_plan_exact.json','w'))
        for a,d,c in sol:print(f'  {a} {d} -> {c}')
        break
    else:
        print(f'entry {entry}: no solution')
