import sys,time,json,traceback
sys.path.insert(0,'runs/devin_swe1');sys.path.insert(0,'env')
import drv
import asgore_turn as at

def logline(txt):
    print(txt,flush=True)
    with open('runs/devin_swe1/asgore_loop.log','a',encoding='utf8') as f:
        f.write(txt+'\n')

def one(i):
    drv.attach()
    s0=at.st(); mh0=str(s0.get('monsterhp','')).split(',')[0]
    logline(f'TURN {i} pre hp={s0.get("hp")} mh={mh0} kills={s0.get("kills")}')
    at.one_turn()
    s1=at.st(); mh1=str(s1.get('monsterhp','')).split(',')[0]
    logline(f'TURN {i} post hp={s1.get("hp")} mh={mh1} kills={s1.get("kills")} mf={s1.get("myfight")} soul={s1.get("soul_x")},{s1.get("soul_y")}')
    return s1

if __name__=='__main__':
    for i in range(3,24):
        try:
            s=one(i)
            try:
                mh=int(str(s.get('monsterhp','0,')).split(',')[0])
            except Exception:
                mh=9999
            if mh<=500:
                logline('ASGORE_NEAR_END threshold reached; stopping fight loop for cutscene handling')
                break
            if s.get('room_name')!='room_battle':
                logline('left battle room; stopping loop')
                break
            time.sleep(.3)
        except Exception:
            logline('EXC '+traceback.format_exc().replace('\n',' | '))
            time.sleep(1)
