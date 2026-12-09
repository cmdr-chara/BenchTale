"""Dijkstra exact-once solver: cost penalizes low-confidence and deadly edges."""
import json, heapq

data=json.load(open('runs/devin_swe1/xoxo_clean_edges.json'))
EDGES={}
for k,v in data.items():
    ns,d=k.split('|')
    node=tuple(int(x) for x in ns.split(','))
    EDGES.setdefault(node,{})[d]=(tuple(v['end']),tuple(v['flips']),v['n'])

E=json.load(open('runs/devin_swe1/xoxo_edges2.json'))
def norm12(p):return (round(p[0]/12)*12, round(p[1]/12)*12)
DEADLY=set()
for m in E['measurements']:
    if m['status']!='rest':
        DEADLY.add((norm12(m['start']),m['dir']))
print('deadly edges:',len(DEADLY))

def cost(node,d,end,flips,n):
    c=10.0/max(1,n)
    if (node,d) in DEADLY:c+=1000
    if n<=1:c+=15  # single-measurement edges risky
    # deadly x156 verticals and x198 down past y120 - extra ban
    if node[0]==156 and d=='down':c+=500
    if node[0] in (198,204) and d=='down' and end[1]>120:c+=500
    return c

def solve(startnode):
    pq=[(0,(startnode,0))]
    prev={(startnode,0):None}
    dist={(startnode,0):0}
    while pq:
        cd,st=heapq.heappop(pq)
        if cd>dist.get(st,1e9):continue
        node,mask=st
        if mask==0xFFF:
            path=[]
            s=st
            while prev[s] is not None:
                s2,d=prev[s]
                path.append((s2[0],d,s[0]))
                s=s2
            return list(reversed(path)),cd
        for d,(end,flips,n) in EDGES.get(node,{}).items():
            fm=0
            for t in flips:fm|=1<<t
            if fm & mask:continue
            nm=mask|fm
            ns=(end,nm)
            nd=cd+cost(node,d,end,flips,n)
            if nd<dist.get(ns,1e9):
                dist[ns]=nd
                prev[ns]=(st,d)
                heapq.heappush(pq,(nd,ns))
    return None,None

results=[]
for entry in sorted(EDGES):
    if entry[0]>40:continue  # west-edge entries only
    sol,c=solve(entry)
    if sol:
        results.append((c,entry,sol))
results.sort()
for c,entry,sol in results[:3]:
    print(f'entry {entry} cost{c:.1f} len{len(sol)}')
best=results[0]
c,entry,sol=best
print(f'BEST entry{entry} cost{c:.1f} len{len(sol)}')
flipinfo=[]
for a,d,cc in sol:
    e,f,n=EDGES[a][d]
    flipinfo.append({'from':list(a),'dir':d,'to':list(cc),'flips':list(f),'n':n})
    print(f'  {a} {d} -> {cc} flips{f} n{n}')
json.dump({'start':list(entry),'plan':[(list(a),d,list(cc)) for a,d,cc in sol],'flipinfo':flipinfo},open('runs/devin_swe1/xoxo_plan_exact.json','w'))
print('saved xoxo_plan_exact.json')
