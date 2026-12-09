import sys,os,time
sys.path.insert(0,os.path.abspath('env'))
sys.path.insert(0,'runs/devin_swe1')
import win32gui
import undertale_bench.suspend as susp
import win32process
from undertale_bench import UndertaleEnv
import numpy as np
def cb(hwnd,found):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd)=='UNDERTALE':found.append(hwnd)
found=[]
win32gui.EnumWindows(cb,found)
_,pid=win32process.GetWindowThreadProcessId(found[0])
for i in range(12):
    try:susp.resume(pid)
    except Exception:pass
time.sleep(1.5)
env=UndertaleEnv(mode='lite',obs_screen=True,step_frames=2,battle_step_frames=2)
env._attach()
st=env.ipc.wait_state(timeout=15)
try:susp.suspend(pid)
except Exception:pass
env._paused=True
try:win32gui.SetWindowPos(found[0],-1,0,0,0,0,0x3)
except Exception:pass
obs=env._obs(st)
def step(keys,n):
    global obs
    obs=env.step({'keys':keys,'hold_frames':n})[0]
    return obs
def pos():return obs['state']['px'],obs['state']['py']
def room():return obs['state']['room_name']
def settle(maxpoll=80):
    pm=None;stable=0
    for j in range(maxpoll):
        step({},3)
        p=pos()
        if room()!='room_tundra_iceentrance':return p,'leave'
        if p==pm:
            stable+=1
            if stable>=2:return p,'rest'
        else:stable=0
        pm=p
    return pos(),'timeout'
def exit_west():
    for i in range(200):
        if room()!='room_tundra_iceentrance':return True
        x,y=pos()
        keys={'left':True}
        if y<115:keys['down']=True
        elif y>130:keys['up']=True
        step(keys,4)
        for j in range(4):step({},2)
    return False
def reenter():
    for i in range(200):
        if room()=='room_tundra_iceentrance':return True
        if room()!='room_tundra_lesserdog':
            step({'right':True},8);continue
        x,y=pos()
        keys={'right':True}
        if y<126:keys['down']=True
        elif y>136:keys['up']=True
        step(keys,6)
    return room()=='room_tundra_iceentrance'
def restore():
    for i in range(120):
        if room()!='room_tundra_icehole':break
        p0=pos()
        step({'up':True},10)
        if pos()==p0:
            step({'left':True},10)
            if pos()==p0:step({'right':True},10)
def reset_board():
    if room()=='room_tundra_icehole':restore()
    if room()=='room_tundra_iceentrance':exit_west()
    if room()!='room_tundra_iceentrance':reenter()
    return room()=='room_tundra_iceentrance'
print('start',pos(),room(),flush=True)
print('reset:',reset_board(),pos(),room(),flush=True)
# save entry screenshot
from stepper import save
save(obs,'c0_entry')
# walk test: can we move vertically at west edge?
p0=pos()
step({'up':True},6)
print('walk up test:',p0,'->',pos(),flush=True)
step({'down':True},12)
print('walk down test: ->',pos(),flush=True)
for j in range(4):step({},2)
print('after settle:',pos(),flush=True)
# east slide from current row - measure first stop
p0=pos()
print('sliding east from',p0,flush=True)
step({'right':True},10)
# poll positions during slide
track=[]
for i in range(40):
    step({},2)
    track.append(pos())
    if room()!='room_tundra_iceentrance':
        print('LEFT ROOM at',pos(),room(),flush=True)
        break
end,stt=settle()
print('slide end:',end,stt,flush=True)
print('track:',track,flush=True)
save(obs,'c1_aftereast')
print('final pos',pos(),room(),flush=True)
# test a north slide from wherever we are
p0=pos()
step({'up':True},10)
end,stt=settle()
print('north slide:',p0,'->',end,stt,flush=True)
save(obs,'c2_afternorth')
# west slide
p0=pos()
step({'left':True},10)
end,stt=settle()
print('west slide:',p0,'->',end,stt,flush=True)
# south slide
p0=pos()
step({'down':True},10)
end,stt=settle()
print('south slide:',p0,'->',end,stt,flush=True)
save(obs,'c3_aftersouth')
print('done',pos(),room(),flush=True)
