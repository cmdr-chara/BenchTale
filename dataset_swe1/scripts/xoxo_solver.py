"""Offline solver: load measured slide graph, simulate tile crossings geometrically,
search for a slide sequence that leaves every tile crossed exactly 1 mod 3 times.
Then output an executable plan."""
import json, random, sys

TILES=[(77,40),(77,60),(118,56),(198,54),(238,38),(157,97),(157,117),(117,120),(117,137),(197,137),(77,179),(238,179)]

def load():
    G=json.load(open('runs/devin_swe1/xoxo_graph.json'))
    # build canonical edge set: node -> dir -> list of observed endpoints
    return G

def norm_node(p):
    return (round(p[0]/6)*6, round(p[1]/6)*6)

def build_graph(G):
    """nodes: positions. edges: node,dir -> endnode (most common observation)."""
    from collections import Counter
    edges={}
    for ns,dd in G['edges'].items():
        node=eval(ns)
        for d,recs in dd.items():
            ends=Counter()
            for r in recs:
                if r['status']=='rest':
                    ends[norm_node(r['end'])]+=1
            if ends:
                edges[(node,d)]=ends.most_common(1)[0][0]
    return edges

def crossings(a,b):
    """tiles crossed sliding straight from a to b (state coords)."""
    res=[]
    dx,dy=b[0]-a[0],b[1]-a[1]
    L=max(abs(dx),abs(dy),1)
    for i,t in enumerate(TILES):
        # distance from tile center to segment
        best=1e9
        for s in range(0,L+1,2):
            px=a[0]+dx*s/L; py=a[1]+dy*s/L
            best=min(best,((px-t[0])**2+(py-t[1])**2)**0.5)
        if best<11: res.append(i)
    return res

def simulate_plan(edges,startnode,plan):
    """plan: list of directions. returns final node + per-tile counts mod3."""
    cnt=[0]*len(TILES)
    node=startnode
    for d in plan:
        end=edges.get((node,d))
        if end is None:return None,None
        for t in crossings(node,end):
            cnt[t]=(cnt[t]+1)%3
        node=end
    return node,cnt

def search(edges,startnode,timebudget=20):
    """randomized greedy search in the actual game state space (simulated)."""
    import time
    best=None
    t0=time.time()
    nodes=list({n for n,d in edges}|{e for e in edges.values()})
    while time.time()-t0<timebudget:
        node=startnode
        cnt=[0]*len(TILES)
        plan=[]
        for steps in range(120):
            need=[(1-c)%3 for c in cnt]
            if all(c%3==1 for c in cnt):
                return plan
            opts=[]
            for d in ['right','up','down','left']:
                end=edges.get((node,d))
                if end is None or end==node:continue
                cr=crossings(node,end)
                score=0
                for t in cr:
                    if need[t]>0: score+=2*need[t]
                    else: score-=3
                score-=0.2
                opts.append((score+random.random()*2.5,d,end,cr))
            if not opts:break
            opts.sort(reverse=True)
            score,d,end,cr=opts[0]
            for t in cr:cnt[t]=(cnt[t]+1)%3
            plan.append(d)
            node=end
        # score final states - keep best partial
        unsat=sum(1 for c in cnt if c%3!=1)
        if best is None or unsat<best[0]:
            best=(unsat,plan[:],node,cnt[:])
    return None if best is None else ('partial',best)

if __name__=='__main__':
    G=load()
    edges=build_graph(G)
    print('edges measured:',len(edges))
    print('sample:')
    for k in list(edges)[:20]:print(k,'->',edges[k])
