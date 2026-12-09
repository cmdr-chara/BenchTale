"""Asriel final phase (bg256) + lost-soul sub-battles (bg87-90) controller.

Never uses FIGHT. Logic decoded from obj_asrielfinal/obj_ripoff_* GML:
- f501==0: ACT slot1 = Struggle (only menu entry); repeat until SAVE appears.
- f501==1: SAVE menu grid -> pick first unsaved soul.
- f501>=2: ACT slot1 (final SAVE / cheap acts for the 12 ending turns).
- bg87-90 lost-soul battles: any ACT x3 saves the soul; always pick slot1.
Heal assistance rides the key command file (disclosed in playlog).
"""
import sys,time,os,datetime
sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'env');sys.path.insert(0,'runs/devin_swe1')
from asriel_auto import AsrielLite,log,flags

LOG2='runs/devin_swe1/asriel_final.log'
def log2(*a):
    line=datetime.datetime.now().strftime('%H:%M:%S')+' '+' '.join(map(str,a))
    print(line,flush=True)
    with open(LOG2,'a',encoding='utf8') as f:f.write(line+'\n')

class FinalLite(AsrielLite):
    def __init__(self):
        super().__init__()
        self.end_bg=None
    def act_slot(self,tx,ty,bg=None):
        if not self.nav_main(193):return 'navmain_fail'
        self.tap('z',2,6)   # open ACT (1 enemy -> straight to act list)
        if bg in (87,88,89,90):
            # lost-soul battles can have two enemies: first z picks first enemy,
            # second confirms the first act slot. any act counts toward the save.
            self.tap('z',2,6)
            self.tap('z',2,8)
            return 'subact_blind'
        if not self.nav_menu(tx,ty):return 'navact_fail'
        self.tap('z',2,8)
        return 'act'

    def pick(self):
        s=self.st();fl=flags(s)
        bg=s.get('battlegroup')
        def fli(i):return fl[i] if len(fl)>i else 0
        if bg in (87,88,89,90):return (64,278),'subact'
        if bg==256:
            f501=fli(501)
            if f501==1:
                if not fli(505):return (64,278),'save_undyne'
                if not fli(506):return (324,278),'save_alphys'
                if not fli(507):return (64,310),'save_papyrus'
                if not fli(508):return (64,342),'save_toriel'
                return (64,278),'save_allsaved'
            return (64,278),'struggle' if f501==0 else 'final_act'
        return (64,278),'unknown'

    def run(self,max_minutes=30):
        t0=time.time();turns=0;lastsig=None
        log2('final_run_start',{k:self.st().get(k) for k in ['hp','plot','kills','battlegroup']})
        try:
            while time.time()-t0<max_minutes*60:
                s=self.st()
                fl=flags(s)
                f501=fl[501] if len(fl)>501 else None
                saved=[fl[i] if len(fl)>i else '?' for i in (505,506,507,508)]
                sig=(s.get('battlegroup'),s.get('hp'),s.get('soul_x'),s.get('soul_y'),s.get('myfight'),f501,tuple(saved))
                if sig!=lastsig:
                    log2('state',sig,'room',s.get('room_name'))
                    lastsig=sig
                if s.get('kills') not in (0,'0'):
                    log2('FATAL_KILL_COUNTER',s.get('kills'));return 'killviolation'
                rn=s.get('room_name')
                if rn=='room_gameover':
                    self.empty(20);continue
                if rn!='room_battle':
                    # memory cutscene / outro cinematics: mash z gently
                    log2('nonbattle',rn)
                    self.tap('z',4,8)
                    continue
                if self.command(s):
                    (tx,ty),why=self.pick()
                    res=self.act_slot(tx,ty,bg=s.get('battlegroup'))
                    turns+=1
                    log2('turn',turns,why,res,'hp',s.get('hp'),'f501',f501,'saved',saved)
                    self.zadvance()
                    continue
                if self.submenu(s):
                    self.tap('x',2,4);continue
                if self.wavepos(s):
                    res=self.dodge_wave()
                    log2('wave',res,'hp',self.st().get('hp'),'f501',f501,'saved',saved)
                    continue
                self.tap('z',2,4)
            log2('final_timeout',self.st());return 'timeout'
        finally:
            self.release()

if __name__=='__main__':
    c=FinalLite()
    print('RESULT',c.run(),flush=True)
