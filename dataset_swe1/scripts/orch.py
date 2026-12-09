# Orchestrator: recover from any state back to water8+ and keep pushing forward.
# Loops forever: inspect room, run the right phase script as subprocess, repeat.
import sys,time,subprocess,json,os
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
STATE='C:/Users/Administrator/AppData/Local/UNDERTALE/bench_state.json'
def st():
    try:return json.load(open(STATE))
    except Exception:return {}
def log(*a):print(time.strftime('%H:%M:%S'),*a,flush=True)
def run(script,timeout=900):
    log('RUN',script)
    try:
        r=subprocess.run([sys.executable,'runs/devin_swe1/'+script],capture_output=True,text=True,timeout=timeout)
        with open('runs/devin_swe1/last_'+script+'.log','w') as fh:fh.write((r.stdout or '')+(r.stderr or ''))
        tail=(r.stdout or '')[-1200:]
        log('EXIT',script,'rc',r.returncode,'tail:',tail.replace('\n',' | '))
        return r.returncode
    except subprocess.TimeoutExpired:
        log('TIMEOUT',script)
        return -9
    except Exception as e:
        log('ERR',script,e);return -1

def kill_strays():
    # Disabled: watchdog is itself a python process and hardcoded pids go stale.
    # Drivers are launched strictly sequentially by this orchestrator.
    return

log('orchestrator start')
while True:
    s=st()
    room=s.get('room_name')
    log('state:',room,s.get('px'),s.get('py'),'hp',s.get('hp'),'plot',s.get('plot'))
    kill_strays()
    if room=='room_gameover':
        run('gameover.py',timeout=120)
    elif room in ('room_water4','room_water_bridgepuzz1'):
        run('mf2.py',timeout=900)
    elif room=='room_water5':
        # if platform not reached mf2 handles it too, but mf2 in water5 loops forever in phase1.
        # so: run mf2 ONLY if player is west of the platform x<400 in corridor area; else vertical220.
        x=s.get('px') or 0
        if x<100:
            run('mf2.py',timeout=900)
        else:
            run('vertical220.py',timeout=900)
            if st().get('room_name')=='room_water5':
                pass  # cross may have partially completed; finish_doorc handles phone+doorC
            run('finish_doorc.py',timeout=300)
    elif room=='room_water6':
        run('finish6.py',timeout=420)
    elif room=='room_water7':
        run('w7weave.py',timeout=300)
    elif room=='room_water8':
        run('w8push.py',timeout=600)
    elif room is None:
        time.sleep(2)
    else:
        log('UNKNOWN/forward room',room,'- running forward explorer')
        run('forward.py',timeout=600)
    time.sleep(2)
