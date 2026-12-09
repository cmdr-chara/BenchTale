"""shared realtime xoxo library - import from executor scripts"""
import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
import numpy as np
from undertale_bench import UndertaleEnv
from undertale_bench import suspend as _susp
import win32gui
import stepper
import tscan2

class X:
    def __init__(self,logfile):
        self.LOG=open(logfile,'w',buffering=1)
        self.t0=time.time()
        env=UndertaleEnv(mode='real-time',obs_screen=True,step_frames=2,battle_step_frames=2)
        env._attach()
        for _ in range(40):
            try:_susp.resume(env._pid)
            except Exception:pass
        env._paused=False
        st=env.ipc.wait_state(timeout=15)
        self.env=env
        self.obs=env._obs(st)
        def cb(hwnd,found):
            if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
        found=[]
        win32gui.EnumWindows(cb,found)
        self.hwnd=found[0] if found else 0
        try:win32gui.SetWindowPos(self.hwnd,-1,0,0,0,0,0x3)
        except Exception:pass
        self.log('connected',self.pos(),self.room())
    def log(self,*a):print(*a,file=self.LOG,flush=True)
    def pos(self):return self.obs['state']['px'],self.obs['state']['py']
    def room(self):return self.obs['state']['room_name']
    def stt(self):return self.obs['state']
    def step(self,keys,n):
        self.obs=self.env.step({'keys':keys,'hold_frames':n})[0]
        return self.obs
    def settle(self,maxpoll=50):
        pm=None;stable=0
        for j in range(maxpoll):
            self.step({},3)
            p=self.pos()
            if self.room()!='room_tundra_iceentrance':return p,'leave'
            if p==pm:
                stable+=1
                if stable>=2:return p,'rest'
            else:stable=0
            pm=p
        return self.pos(),'timeout'
    def scan(self,tag=''):
        try:win32gui.SetWindowPos(self.hwnd,-1,0,0,0,0,0x3)
        except Exception:pass
        self.step({},2)
        scr=np.array(self.obs['screen'])
        s,cam,nm,res=tscan2.scan_report(scr,*self.pos())
        named={tscan2.TNAME.get(k,k):v for k,v in sorted(res.items())}
        self.log('scan',tag,s,named,'pos',self.pos())
        return s,named
    def slide(self,d,hold=12):
        p0=self.pos()
        self.step({d:True},hold)
        end,st=self.settle()
        self.log(f'slide {d}: {p0}->{end} [{st}]',round(time.time()-self.t0,1))
        return end,st
    def save(self,name):
        stepper.save(self.obs,name)
    def restore(self):
        """climb out of icehole"""
        for i in range(150):
            r=self.room()
            if r!='room_tundra_icehole':
                self.log('restore exit room',r,self.pos())
                return r
            p0=self.pos()
            self.step({'up':True},10)
            if self.pos()==p0:
                self.step({'left':True},10)
                if self.pos()==p0:self.step({'right':True},10)
        return self.room()
