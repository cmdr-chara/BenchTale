import sys,time
sys.path.insert(0,'runs/devin_swe1')
import litectl as c

def flag511():
 f=c.st().get('flags_csv','').split(',')
 return int(f[511] or 0) if len(f)>511 else -1

def advance(timeout=35):
 t0=time.time();presses=0;idle=0
 while time.time()-t0<timeout:
  s=c.st();inter=s.get('interact');dial=s.get('dialogue')
  if inter==0:
   idle+=1
   if idle>=2:return True,presses,flag511()
   time.sleep(.08);continue
  idle=0
  c.tap('z',0.07);presses+=1
 return False,presses,flag511()
if __name__=='__main__':
 print('pre','inter',c.st().get('interact'),'flag',flag511(),c.pos())
 print('advance',advance(float(sys.argv[1]) if len(sys.argv)>1 else 35),'inter',c.st().get('interact'),c.pos())
