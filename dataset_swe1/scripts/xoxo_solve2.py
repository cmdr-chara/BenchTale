"""Exact solver using instrumented edge measurements.
Consensus incidence: a tile counts as flipped by an edge only if a majority of that
edge's measurements agree (and neither scan state was unknown)."""
import json, random, time, sys
from collections import Counter

def norm(p):return (round(p[0]/6)*6, round(p[1]/6)*6)

def load():
    E=json.load(open('runs/devin_swe1/xoxo_edges2.json'))
    edges={}
    for m in E['measurements']:
        if m['status']!='rest' or not m.get('after'):continue
        node=norm(m['start']);end=norm(m['end'])
        if node==end:continue
        key=(node,m['dir'])
        edges.setdefault(key,[]).append(m)
    # consensus
    out={}
    for key,ms in edges.items():
        ends=Counter(norm(m['end']) for m in ms)
        end=ends.most_common(1)[0][0]
        flipcount=Counter()
        total=Counter()
        for m in ms:
            for i in range(12):
                b,a=m['before'][i],m['after'][i]
                if b in 'BRG' and a in 'BRG':
                    total[i]+=1
                    if b!=a:flipcount[i]+=1
        flips=[]
        for i in range(12):
            if total[i]>0 and flipcount[i]>total[i]*0.5:
                flips.append(i)
        out[key]=(end,tuple(sorted(flips)),len(ms))
    return out

def search(edges,startnode,budget=30,verbose=False):
    random.seed()
    t0=time.time()
    best=None
    while time.time()-t0<budget:
        node=startnode;cnt=[0]*12;plan=[]
        for steps in range(160):
            if all(c%3==1 for c in cnt):
                return plan,node,cnt
            need=[(1-c)%3 for c in cnt]
            opts=[]
            for d in ['right','up','down','left']:
                key=(node,d)
                if key not in edges:continue
                end,flips,n=edges[key]
                sc=-0.1
                for t in flips:
                    if need[t]>0:sc+=2.0*need[t]
                    else:sc-=2.5
                opts.append((sc+random.random()*3,d,end,flips))
            if not opts:break
            opts.sort(reverse=True)
            sc,d,end,flips=opts[0]
            for t in flips:cnt[t]=(cnt[t]+1)%3
            plan.append((node,d,end))
            node=end
        unsat=sum(1 for c in cnt if c%3!=1)
        if best is None or unsat<best[0]:best=(unsat,len(plan),plan[:],cnt[:])
    if verbose and best:print('best unsat',best[0],'len',best[1],'cnt',best[3])
    return None,best

if __name__=='__main__':
    edges=load()
    print('edges with incidence:',len(edges))
    cov=set()
    for k,(e,f,n) in edges.items():cov.update(f)
    print('tiles covered:',sorted(cov))
    TILES=[(79,40),(79,60),(159,100),(159,120),(119,120),(119,140),(239,40),(119,60),(199,60),(199,140),(79,180),(239,180)]
    print('uncovered:',[(i,TILES[i]) for i in range(12) if i not in cov])
    for k in list(edges)[:15]:print(k,edges[k])
