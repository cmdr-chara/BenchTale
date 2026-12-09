"""Epilogue driver v2: z-mash through scripted dialogue; when control is truly
free, walk north toward the barrier. Handles choicer carefully (never blind-z
a choicer; pick left/first deliberately)."""
import sys,time,os,datetime
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
from asriel_auto import AsrielLite

def log3(*a):
    line=datetime.datetime.now().strftime('%H:%M:%S')+' '+' '.join(map(str,a))
    print(line,flush=True)
    with open('runs/devin_swe1/epilogue.log','a',encoding='utf8') as f:f.write(line+'\n')

class Epi2(AsrielLite):
    def free_move_test(self):
        s=self.st();y0=s.get('py');x0=s.get('px')
        self.run_frames({'up':True},15)
        s2=self.st()
        return abs((s2.get('py') or 0)-(y0 or 0))+abs((s2.get('px') or 0)-(x0 or 0))>8
    def run(self,max_minutes=30):
        t0=time.time();lastsig=None;lastmsg=None;free=False
        log3('epi2_start',{k:self.st().get(k) for k in ['room_name','px','py','plot','kills']})
        try:
            while time.time()-t0<max_minutes*60:
                s=self.st()
                rn=s.get('room_name') or ''
                sig=(rn,s.get('px'),s.get('py'),s.get('interact'),free)
                if sig!=lastsig:log3('state',sig,'plot',s.get('plot'));lastsig=sig
                m=str(s.get('msg') or '')[:80]
                if m!=lastmsg:log3('msg',m);lastmsg=m
                if s.get('kills') not in (0,'0'):
                    log3('FATAL_KILL',s.get('kills'));return 'killviolation'
                if (s.get('choicer') or 0) not in (0,):
                    log3('CHOICER_DETECTED',s.get('choicer'),'choice',s.get('choice'),'- stopping for manual review')
                    return 'choicer'
                if not free:
                    # mash z in bursts, then test if movement unlocked
                    for _ in range(5):self.tap('z',3,5)
                    if self.free_move_test():
                        free=True;log3('CONTROL_FREE at',self.st().get('px'),self.st().get('py'),rn)
                    continue
                # free control: walk north; if blocked sideways-step
                p0=(s.get('px'),s.get('py'))
                self.run_frames({'up':True},25)
                s2=self.st();p1=(s2.get('px'),s2.get('py'))
                if p0==p1:
                    self.run_frames({'left':True,'up':True},15)
                    self.run_frames({'right':True,'up':True},15)
                if s2.get('interact'):
                    free=False;log3('control lost - back to mashing')
                # relock check occasionally by room/dialogue change is implicit
        finally:
            self.release()

if __name__=='__main__':
    c=Epi2()
    print('RESULT',c.run(),flush=True)
