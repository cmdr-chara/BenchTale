import sys,time
sys.stdout.reconfigure(encoding="utf8",errors="replace")
sys.path.insert(0,"env");sys.path.insert(0,"runs/devin_swe1")
import drv,precise

def recover():
    drv.attach();precise.rel()
    for i in range(140):
        s=drv.st()
        if s.get("room_name")=="room_fire_hotellobby":return True
        drv.tap("z",.07);time.sleep(.08)
    return False
for attempt in range(1,9):
    print("ATTEMPT",attempt,"recover",flush=True)
    print("recok",recover(),drv.st().get("room_name"),drv.pos(),"hp",drv.st().get("hp"),flush=True)
    import retrace_to_knight
    ok=retrace_to_knight.main()
    print("ATTEMPT",attempt,"RESULT",ok,"room",drv.st().get("room_name"),"hp",drv.st().get("hp"),"kills",drv.st().get("kills"),flush=True)
    if ok and not drv.ib():break
