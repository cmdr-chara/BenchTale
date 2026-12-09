import sys,time,datetime
sys.path.insert(0,'runs/devin_swe1')
import litectl as L

def snaplabel(label):
    try:L.shot('runs/devin_swe1/finalscene_'+label+'.png')
    except Exception as e:print('shoterr',e,flush=True)

def compact(s):
    return {k:s.get(k) for k in ['room_name','px','py','interact','dialogue','choicer','choice','mv','cs','plot','kills']}

def watch(maxsec=180, stop_choice=True, tag='watch'):
    t0=time.time();lastsig=None;lastmsg=None;idx=0;lastshot=0
    print('WATCHSTART',tag,compact(L.st()),flush=True)
    while time.time()-t0<maxsec:
        s=L.st();now=time.time()-t0
        sig=(s.get('room_name'),s.get('dialogue'),s.get('choicer'),s.get('choice'),s.get('interact'),s.get('mv'))
        msg=str(s.get('msg') or '')
        if sig!=lastsig:
            print('SIG',round(now,2),sig,compact(s),flush=True);lastsig=sig
        if msg!=lastmsg:
            print('MSG',round(now,2),repr(msg[-1200:]),flush=True);lastmsg=msg
            snaplabel(f'{tag}_msg{idx:02d}');idx+=1
        if now-lastshot>7:
            snaplabel(f'{tag}_t{int(now):03d}');lastshot=now
        if (s.get('choicer') or 0)!=0:
            print('CHOICER',round(now,2),s.get('choicer'),s.get('choice'),flush=True)
            snaplabel(f'{tag}_CHOICER')
            if stop_choice:return 'choicer'
        if s.get('room_name')!='room_outsideworld':
            print('ROOMLEFT',round(now,2),s.get('room_name'),compact(s),flush=True)
            snaplabel(f'{tag}_roomleft')
            return 'roomleft'
        if (s.get('dialogue') or 0)!=0:
            L.tap('z',0.45)
        else:
            time.sleep(.45)
    print('WATCHTIMEOUT',compact(L.st()),flush=True)
    return 'timeout'

if __name__=='__main__':
 print('RESULT',watch(tag='afteramb'),flush=True)
