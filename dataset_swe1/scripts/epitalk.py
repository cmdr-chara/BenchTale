import sys,time
sys.path.insert(0,'runs/devin_swe1')
import litectl as L
from lnav import nav

def probe(faces=('up','left','right','down')):
    for face in faces:
        L.hold([face],0.022)
        L.tap('z',0.16)
        s=L.st()
        print('try',face,'dlg',s.get('dialogue'),'pos',L.pos(),flush=True)
        if s.get('dialogue'):
            return True
    return False

def capture(prefix,maxpages=14,delay=1.7):
    for i in range(maxpages):
        time.sleep(delay)
        L.shot(f'runs/devin_swe1/{prefix}_{i}.png')
        s=L.st();print(prefix,i,'dialog',s.get('dialogue'),flush=True)
        if not s.get('dialogue'):return i
        L.tap('z',0.08)
    return maxpages

def goto(points):
    for tar in points:
        r=nav(tar[0],tar[1],tol=3,timeout=5)
        print('nav',tar,r,flush=True)
    L.shot('runs/devin_swe1/approach_latest.png')
