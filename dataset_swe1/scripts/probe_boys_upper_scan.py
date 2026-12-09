import sys,time
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import drv,qflee
from rlib import diag,dead

drv.attach();print('start',drv.st().get('room_name'),drv.pos(),flush=True)
cur=drv.st().get('room_name')

def bailcheck(s):
 if dead():print('DEAD',flush=True);sys.exit(1)
 if s.get('room_name')!=cur:
  print('ROOMEXIT',cur,'->',s.get('room_name'),'pos',drv.pos(),'objs',s.get('objs'),flush=True);sys.exit(0)
 if s.get('in_battle'):
  print('battle',s.get('battlegroup'),flush=True);qflee.flee()
 if s.get('dialogue') or s.get('choicer'):
  print('text',(s.get('msg') or '')[-120:],flush=True);drv.tap('z',.2);time.sleep(.25)

def moveto(tx,ty,timeout=8):
 t0=time.time();last=None;stuck=0
 while time.time()-t0<timeout:
  s=drv.st();bailcheck(s)
  p=drv.pos()
  if p[0] is None:time.sleep(.1);continue
  x,y=p
  if abs(x-tx)<=3 and abs(y-ty)<=3:return True,p
  keys=[]
  if x<tx-3:keys.append('right')
  elif x>tx+3:keys.append('left')
  if y<ty-3:keys.append('down')
  elif y>ty+3:keys.append('up')
  if not keys:return True,p
  diag(keys,.22)
  if drv.pos()==p:
   stuck+=1
   if stuck>3:
    # perpendicular nudge
    extra='down' if keys and keys[0] in ('left','right') else 'right'
    diag([keys[0] if keys else 'up',extra],.18);stuck=0
  else:stuck=0
 return False,drv.pos()

# first enter shaft bottom if needed, then scan upper rows eastward
rows=[86,95,105,115,125,135,100,120]
best=[]
tstart=time.time()
for row in rows:
 if time.time()-tstart>75:break
 ok,p=moveto(127,row,timeout=8)
 print('align row',row,'ok',ok,'p',p,flush=True)
 x0,y0=p if p[0] is not None else (127,row)
 t0=time.time();maxx=x0
 while time.time()-t0<6:
  s=drv.st();bailcheck(s)
  p=drv.pos()
  if p[0] is None:continue
  x,y=p;maxx=max(maxx,x)
  # hold east with slight correction to stay at row
  keys=['right']
  if y<row-3:keys.append('down')
  elif y>row+3:keys.append('up')
  diag(keys,.24)
 print('rowscan',row,'maxx',maxx,'end',drv.pos(),flush=True)
 best.append((maxx,row,drv.pos()))
 if maxx>500:break
print('summary',best,'final',drv.st().get('room_name'),drv.pos(),flush=True)
