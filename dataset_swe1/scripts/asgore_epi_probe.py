import sys,time
sys.path.insert(0,'runs/devin_swe1')
from epi_ctl import nav,st,tap,zero,state_summary,hold
from PIL import ImageGrab
print('start',state_summary(),flush=True)
# west edge north, then east along top tiles, then south down red carpet
for wp in [(37,145),(75,125),(145,125),(153,165),(153,190)]:
    print('wp',wp,nav(*wp,timeout=10),state_summary(),flush=True)
# face up toward Asgore then interact once
hold('up',.08);tap('z',.8)
print('after z',state_summary(),flush=True)
ImageGrab.grab().save('runs/devin_swe1/asgore_epi_probe_end.png')
zero()
