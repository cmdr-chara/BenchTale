"""True-pacifist epilogue driver: z through dialogue, walk north to the barrier."""
import sys,time,os,datetime
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
from asriel_auto import AsrielLite,log,flags

def log3(*a):
    line=datetime.datetime.now().strftime('%H:%M:%S')+' '+' '.join(map(str,a))
    print(line,flush=True)
    with open('runs/devin_swe1/epilogue.log','a',encoding='utf8') as f:f.write(line+'\n')

class Epi(AsrielLite):
    def run(self,max_minutes=25):
        t0=time.time();lastsig=None;stuck=0;lastpos=None;mode='north'
        log3('epilogue_start',{k:self.st().get(k) for k in ['room_name','px','py','plot','kills']})
        try:
            while time.time()-t0<max_minutes*60:
                s=self.st()
                sig=(s.get('room_name'),s.get('px'),s.get('py'),s.get('plot'),s.get('interact'),s.get('dialogue'))
                if sig!=lastsig:
                    log3('state',sig,'kills',s.get('kills'))
                    lastsig=sig
                rn=s.get('room_name') or ''
                if rn=='room_battle':
                    # no battles expected in epilogue; flee is impossible vs scripts, just z
                    self.tap('z',3,6);continue
                if s.get('kills') not in (0,'0'):
                    log3('FATAL_KILL',s.get('kills'));return 'killviolation'
                # credits/end screens: just mash z gently and report
                if 'credit' in rn or 'end' in rn.lower() and rn!='room_end_castle':
                    log3('endroom',rn)
                    self.tap('z',4,10)
                    continue
                dia=(s.get('dialogue') or 0)
                # dialogue/writer active -> z; else walk north
                msg=str(s.get('msg') or '')
                inter=s.get('interact') or 0
                if dia or inter:
                    self.tap('z',3,8)
                    stuck=0
                else:
                    # walk north in bursts; track progress
                    pos=(s.get('px'),s.get('py'))
                    self.run_frames({'up':True},10)
                    s2=self.st();pos2=(s2.get('px'),s2.get('py'))
                    if pos==pos2:
                        stuck+=1
                        if stuck%4==1:log3('stuck_at',pos,'trying sidestep')
                        # sidestep alternating directions to get around obstacles
                        self.run_frames({'left':True,'up':True},8)
                        self.run_frames({'right':True,'up':True},8)
                    else:
                        stuck=0
                    if pos2!=pos:log3('move',pos,'->',pos2)
        finally:
            self.release()

if __name__=='__main__':
    c=Epi()
    print('RESULT',c.run(),flush=True)
