import sys,time
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import drv
from flowey_auto import combo

def flag(st,n):
 try:return int(float(st.get('flags_csv','').split(',')[n]))
 except Exception:return None

def run(until_room=None,until_flag=None,maxsec=600,name='cutscene'):
 drv.attach();ipc=drv.env.ipc
 start=time.time();phase=0;lastlog=0;lastroom=drv.st().get('room_name')
 print('start',name,lastroom,'flag',until_flag,flush=True)
 while time.time()-start<maxsec:
  phase=(phase+1)%4
  keys={'z':True} if phase in (0,1) else {}
  try:combo(ipc,keys,wait=True,timeout=2)
  except Exception as e:
   print('combo err',repr(e),flush=True)
   try:drv.attach();ipc=drv.env.ipc
   except Exception:pass
  st=drv.st();rn=st.get('room_name')
  if time.time()-lastlog>5:
   print('t',round(time.time()-start,1),'room',rn,'frame',st.get('frame'),'kills',st.get('kills'),'f88',flag(st,88),'f389',flag(st,389),'f493',flag(st,493),'dialog',st.get('dialogue'),flush=True)
   lastlog=time.time()
  if rn!=lastroom:
   print('ROOMCHANGE',lastroom,'->',rn,'frame',st.get('frame'),flush=True)
   lastroom=rn
  if until_room and rn==until_room:
   print('target room reached',rn,flush=True);break
  if until_flag and flag(st,until_flag[0])==until_flag[1]:
   print('target flag reached',until_flag,flush=True);break
  time.sleep(.026)
 try:combo(ipc,{},wait=False)
 except Exception:pass
 st=drv.st();print('done',st.get('room_name'),'kills',st.get('kills'),'f88',flag(st,88),'f389',flag(st,389),'f493',flag(st,493),flush=True)

if __name__=='__main__':
 import sys
 args=sys.argv[1:]
 uf=None
 if len(args)>=3 and args[1]=='flag':uf=(int(args[2].split('=')[0]),int(args[2].split('=')[1]))
 run(until_room=args[0] if args else None,until_flag=uf,maxsec=int(args[3]) if len(args)>3 else 600)
