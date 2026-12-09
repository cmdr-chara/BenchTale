"""manual helper - one call executes a list of directions then reports scan"""
import sys
sys.path.insert(0,'runs/devin_swe1')
from stepper import connect,step,save
import numpy as np
from xoxo_scan import scan_state
def run(dirs):
    env,obs=connect(step_frames=2,battle_step_frames=2,obs_screen=True)
    def pos():return obs['state']['px'],obs['state']['py']
    def room():return obs['state']['room_name']
    print('start',pos(),room(),flush=True)
    for d in dirs:
        obs=step(env,{d:True},12)[0]
        pm=None
        for j in range(50):
            obs=step(env,{},3)[0]
            p=pos()
            if room()!='room_tundra_iceentrance':break
            if p==pm:break
            pm=p
        print(d,'->',pos(),room(),flush=True)
        if room()!='room_tundra_iceentrance':break
    if room()=='room_tundra_iceentrance':
        st=scan_state(np.array(obs['screen']))
        print('scan',''.join(st.get(i,'?') for i in range(12)),flush=True)
        save(obs,'manual_state')
    sys.exit(0)
if __name__=='__main__':
    run(sys.argv[1:])
