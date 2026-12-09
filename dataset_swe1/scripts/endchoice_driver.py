import sys,time
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import drv
from flowey_auto import combo,latest_scan

def log(*a): print(*a,flush=True)

def main():
    drv.attach(); ipc=drv.env.ipc
    combo(ipc,{},['scan'],wait=True)
    time.sleep(.1)
    zphase=0; selected=False; start=time.time(); lastlog=0
    while time.time()-start<180:
        objs,vals=latest_scan(ipc)
        heart=objs.get('obj_fakeheart') or objs.get('obj_vsflowey_heart') or objs.get('obj_heart')
        anybt=objs.get('obj_anybt')
        keys={}
        # The mercy button's logical origin is x=452. Its collision rectangle starts
        # farther left, so keep moving into it instead of stopping at first pixel contact.
        if heart and anybt and not selected:
            hx,hy=heart
            if hx<454: keys['right']=True
            elif hx>466: keys['left']=True
            if hy<298: keys['down']=True
            elif hy>306: keys['up']=True
            # Generate slow, unambiguous z edges while overlapping the MERCY button.
            if hx>=430:
                zphase=(zphase+1)%6
                if zphase in (0,1,2): keys['z']=True
        else:
            # After selection (buttons vanish), z-advance the long mercy dialogue.
            zphase=(zphase+1)%4
            if zphase in (0,1): keys['z']=True
        combo(ipc,keys,['scan'],wait=True)
        if time.time()-lastlog>1.5:
            s=drv.st();log('t',round(time.time()-start,1),'room',s.get('room_name'),'frame',s.get('frame'),'kills',s.get('kills'),'heart',heart,'anybt',anybt,'nobjs',len(objs),'keys',keys)
            lastlog=time.time()
        if anybt is None:
            selected=True
        if drv.st().get('room_name')!='room_flowey_endchoice':
            log('left endchoice',drv.st().get('room_name'))
            break
        time.sleep(.04)
    combo(ipc,{},wait=False)
main()
