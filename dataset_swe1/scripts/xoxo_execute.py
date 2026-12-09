"""Solution executor: given measured graph + solver output plan, execute the slide
sequence in-game with position verification, then verify all-red and head east.
Usage: python xoxo_execute.py  (runs solver first, then executes)
"""
import sys, json, time
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect, step, save
import numpy as np

TILES=[(77,40),(77,60),(118,56),(198,54),(238,38),(157,97),(157,117),(117,120),(117,137),(197,137),(77,179),(238,179)]

def nk(p):return f"{round(p[0]/6)*6, {round(p[1]/6)*6}}" if False else f"{round(p[0]/6)*6},{round(p[1]/6)*6}"

def crossings(a,b):
    res=[]
    dx,dy=b[0]-a[0],b[1]-a[1]
    L=max(abs(dx),abs(dy),1)
    for i,t in enumerate(TILES):
        best=1e9
        for s in range(0,L+1,2):
            px=a[0]+dx*s/L;py=a[1]+dy*s/L
            best=min(best,((px-t[0])**2+(py-t[1])**2)**0.5)
        if best<11:res.append(i)
    return res

def build_rest_graph(G):
    edges={}
    for ns,dd in G['edges'].items():
        node=eval(ns) if isinstance(ns,str) else ns
        for d,e in dd.items():
            if e['status']=='rest':
                end=tuple(e['end'])
                edges[(node,d)]=end
    return edges

def search(edges,startnode,budget=25):
    import random,time
    random.seed()
    t0=time.time()
    bestscore=999
    while time.time()-t0<budget:
        node=startnode
        cnt=[0]*len(TILES)
        plan=[]
        visited_nodes=set()
        for steps in range(150):
            if all(c%3==1 for c in cnt):
                return plan
            need=[(1-c)%3 for c in cnt]
            opts=[]
            for d in ['right','up','down','left']:
                end=edges.get((node,d))
                if end is None or end==node:continue
                cr=crossings(node,end)
                sc=-0.1
                for t in cr:
                    if need[t]>0:sc+=2.0*need[t]
                    else:sc-=2.5
                opts.append((sc+random.random()*3,d,end,cr))
            if not opts:break
            opts.sort(reverse=True)
            sc,d,end,cr=opts[0]
            for t in cr:cnt[t]=(cnt[t]+1)%3
            plan.append(d);node=end
        unsat=sum(1 for c in cnt if c%3!=1)
        if unsat<bestscore:bestscore=unsat
    return None

if __name__=='__main__':
    G=json.load(open('runs/devin_swe1/xoxo_graph2.json'))
    edges=build_rest_graph(G)
    print('rest edges:',len(edges))
    # find start: entry area nodes x<40 (snow) - solution must begin on ice; pick any node as start for search test
    nodes=sorted({n for n,d in edges}|{e for e in edges.values()})
    print('nodes:',len(nodes))
    print(nodes[:40])
