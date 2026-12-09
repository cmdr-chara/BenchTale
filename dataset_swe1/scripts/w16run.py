import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,rlib
from taschase import recover_gameover
from tailwalk import walk
from rlib import log,dead

WAY=[(20,110),(200,110),(200,220),(220,220),(220,230),(340,230),(340,345),(360,345),(360,365),(400,365),(400,230),(480,230),(480,110),(540,110),(540,230),(575,230),(605,230)]

def main():
 drv.attach()
 for cyc in range(12):
  s=drv.st();rm=s.get('room_name')
  log('w16 cycle',cyc,rm,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
  if rm=='room_gameover':recover_gameover();continue
  if rm=='room_water16':
   # Skip already-completed prefix based on current position.
   x,y=drv.pos();way=list(WAY)
   if x is not None:
    best=0;bd=99999
    for i,p in enumerate(way):
     d=abs(x-p[0])+abs(y-p[1])
     if d<bd:bd=d;best=i
    # if close to a later waypoint, start there; otherwise start from scratch geometry still safe
    way=way[best+1:] if bd<18 else way
   ok,why=walk(way,room=rm,maxt=95,pushlast={'right'})
   log('w16 walk',ok,why,drv.st().get('room_name'),drv.pos(),'hp',drv.st().get('hp'))
   if ok:continue
   return 1
  log('w16 unhandled/complete',rm,drv.pos(),'hp',s.get('hp'),'plot',s.get('plot'))
  drv.shot('runs/devin_swe1/w16done.png')
  return 0
 return 1
if __name__=='__main__':sys.exit(main())
