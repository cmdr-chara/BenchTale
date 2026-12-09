import sys,time
sys.path.insert(0,'runs/devin_swe1')
from epi_ctl import state_summary,nav,keys,zero,st
def walk(wps,then=None,timeout=12):
 for p in wps:
  r=nav(p[0],p[1],tol=3,timeout=timeout)
  print('wp',p,r[0:2],state_summary()['px'],state_summary()['py'])
  if not r[0]:
   return False
 return True
