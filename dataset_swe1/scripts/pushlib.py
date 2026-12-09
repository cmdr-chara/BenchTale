import sys,time
sys.path.insert(0,'runs/devin_swe1')
from epi_ctl import state_summary,keys,zero,hold,nav
def weave(tx,ty,tries=16):
 for i in range(tries):
  s=state_summary()
  dx,dy=tx-s['px'],ty-s['py']
  if abs(dx)<=4 and abs(dy)<=4:return True
  d={}
  if dx>2:d['right']=True
  elif dx<-2:d['left']=True
  if dy>2:d['down']=True
  elif dy<-2:d['up']=True
  if not d:break
  keys(d);time.sleep(.3);zero();time.sleep(.04)
 return abs(state_summary()['px']-tx)<=6 and abs(state_summary()['py']-ty)<=6
def go(tx,ty,timeout=12):
 r=nav(tx,ty,tol=3,timeout=timeout)
 if not r[0]:
  return weave(tx,ty)
 return True
def holdtap(d,sec):keys({d:True});time.sleep(sec);zero()
def waitroom(name,timeout=8):
 t=time.time()
 while time.time()-t<timeout:
  if state_summary()['room_name']==name:return True
  time.sleep(.2)
 return False
def cur():s=state_summary();return (s['room_name'],s['px'],s['py'],s['interact'])
