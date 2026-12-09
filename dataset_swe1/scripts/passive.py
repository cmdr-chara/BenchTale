import json,time,sys
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
STATE='C:/Users/Administrator/AppData/Local/UNDERTALE/bench_state.json'
out=open('runs/devin_swe1/passivelog.txt','a')
last=None
t0=time.time()
while time.time()-t0<600:
    try:
        s=json.load(open(STATE))
    except Exception:
        time.sleep(0.15);continue
    key=(s.get('room_name'),s.get('px'),s.get('py'),s.get('hp'),s.get('in_battle'),s.get('dialogue'))
    hp=s.get('hp')
    line='%.1f %s (%s,%s) hp%s b%s d%s mv%s intr%s\n'%(time.time()-t0,s.get('room_name'),s.get('px'),s.get('py'),hp,s.get('in_battle'),s.get('dialogue'),s.get('mv'),s.get('intr'))
    # log on hp change or battle change or every 20 samples
    if last is None or hp!=last.get('hp') or s.get('in_battle')!=last.get('in_battle') or s.get('room_name')!=last.get('room_name') or True:
        out.write(line);out.flush()
    last=s
    time.sleep(0.35)
out.close()
