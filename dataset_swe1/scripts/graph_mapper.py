"""Slide graph mapper: discover stop points and slide edges in the ice field."""
import sys,time,json,os
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
import numpy as np
LOG=open('runs/devin_swe1/graph_mapper.log','a')
def log(m):
    LOG.write(m+'\n');LOG.flush();print(m,flush=True)
env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
def pos():return obs['state'].get('px'),obs['state'].get('py')
def room():return obs['state'].get('room_name')
def restore():
    for i in range(30):
        if room()!='room_tundra_icehole':break
        if pos()[0]<=28:xw({'up':True},10)
        else:xw({'left':True},10)
    for i in range(25):
        if room()!='room_tundra_icehole':break
        xw({'up':True},12)
    return room()=='room_tundra_iceentrance'
def xw(keys,frames,st=1):
    global obs
    k=dict(keys);k['x']=True
    obs,*_=step(env,k,frames)
    for j in range(st):
        obs,*_=step(env,{},2)
    return pos()
def slide(direction):
    """commit to a slide: hold dir 20f, then wait for stabilization. returns (end_pos,fell,track)"""
    global obs
    start=pos()
    obs,*_=step(env,direction,20)
    track=[pos()]
    stable=0
    last=pos()
    for i in range(60):
        obs,*_=step(env,{},3)
        p=pos()
        if room()!='room_tundra_iceentrance':
            return p,True,track
        track.append(p)
        if abs(p[0]-last[0])<2 and abs(p[1]-last[1])<2:
            stable+=1
            if stable>=4:break
        else:stable=0
        last=p
    return pos(),False,track
def colorcount():
    scr=np.array(obs['screen'])
    r,g,b=scr[:,:,0].astype(int),scr[:,:,1].astype(int),scr[:,:,2].astype(int)
    return {'blue':int(((b>180)&(r<100)&(g<100)).sum()),'red':int(((r>180)&(b<100)&(g<100)).sum()),'green':int(((g>150)&(r<120)&(b<120)&(g>r+60)).sum())}

start=time.time()
if room()=='room_tundra_icehole':restore()
log('START graph mapping')
# explore: from current stop point, slide in each of 4 directions, record outcomes
stops={}  # (x,y) -> {dir: (endx,endy)}
edges=[]
visited=set()
def key(p):return (round(p[0]/8)*8,round(p[1]/8)*8)
queue=[]
p0=pos()
queue.append(p0)
iters=0
while queue and time.time()-start<2400 and iters<120:
    iters+=1
    if room()=='room_tundra_icehole':
        restore();continue
    if room()!='room_tundra_iceentrance':
        if obs['state'].get('in_battle'):
            for _ in range(40):
                obs,*_=step(env,{'right':True},2)
                obs,*_=step(env,{'z':True},2)
                if not obs['state'].get('in_battle'):break
        continue
    cur=pos()
    ck=key(cur)
    if ck in visited:
        if queue:queue.pop(0)
        # navigate toward next queue target crudely: random slides
        continue
    visited.add(ck)
    log(f'stop point {ck} (#{len(visited)})')
    for dname,dkeys in [('E',{'right':True}),('W',{'left':True}),('N',{'up':True}),('S',{'down':True})]:
        if room()!='room_tundra_iceentrance':break
        c0=colorcount()
        endp,fell,track=slide(dkeys)
        c1=colorcount()
        if fell:
            log(f'  {dname}: FELL')
            restore()
        else:
            ek=key(endp)
            log(f'  {dname}: -> {ek} colors {c0}->{c1}')
            edges.append({'from':ck,'dir':dname,'to':ek})
            if ek not in visited and ek not in [key(q) for q in queue]:
                queue.append(endp)
        # after each slide we're somewhere new - re-evaluate current position
        break_out=False
        # if we ended somewhere already mapped, continue mapping from there next iteration
    # save graph incrementally
    json.dump({'edges':edges,'visited':[list(v) for v in visited]},open('runs/devin_swe1/slide_graph.json','w'))
log(f'END stops{len(visited)} edges{len(edges)}')
sys.exit(0)
